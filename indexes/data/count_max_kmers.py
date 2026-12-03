#!/usr/bin/env python3
"""Run on Linux with Python 3.8+.

Usage: python3 run.py TOOL INPUT_DIR OUTPUT_FILE BUDGET_GIB PER_INSTANCE_GIB

The budget is the RAM available for tool instances after reserving memory
for the OS, this script, and other workloads. PER_INSTANCE_MIB must cover
the tool and its subprocesses. The tool's -ram flag is assumed to use MiB.
Keep OUTPUT_FILE and the system temporary directory outside INPUT_DIR.
"""

import argparse
import fcntl
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

TOOL = "/WORKS/aregnier/tuna/build/tuna"

def raise_walk_error(error):
    raise error


def input_files(root):
    for directory, _, names in os.walk(root, onerror=raise_walk_error):
        for name in names:
            path = Path(directory) / name
            if path.is_file() and path.suffix in ('.fna', '.fa', 'fasta', '.gz'):
                yield path


def run_one(path, ram_mib):
    with tempfile.TemporaryDirectory() as work_dir:
        command = [
            TOOL, "-hp", "-ci", "1", "-w", work_dir, "-co", "-t", "1",
            "-ram", str(ram_mib), str(path), os.devnull,
        ]
        count = None
        with subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        ) as process:
            for line in process.stderr:
                if b"unique_kmers" in line:
                    fields = line.split(b":", 2)
                    if len(fields) >= 2 and fields[1].strip():
                        count = fields[1].strip()

            status = process.wait()
            if status:
                raise RuntimeError(f"tool exited with status {status}")

    if count is None:
        raise RuntimeError("stderr contained no unique_kmers count")

    # Keep one line per file, including filenames with tabs or newlines.
    filename = os.fsencode(path).replace(b"\\", b"\\\\")
    filename = filename.replace(b"\t", b"\\t").replace(b"\n", b"\\n")
    filename = filename.replace(b"\r", b"\\r")
    return count + b"\t" + filename + b"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_file", type=Path)
    parser.add_argument("budget_gib", type=int)
    parser.add_argument("per_instance_gib", type=int)
    args = parser.parse_args()

    if args.budget_gib <= 0 or args.per_instance_gib <= 0:
        parser.error("memory values must be positive")

    max_jobs = args.budget_gib // args.per_instance_gib
    if max_jobs == 0:
        parser.error("the memory budget cannot fit one instance")

    root = args.input_dir.resolve()
    output = args.output_file.resolve()
    if not root.is_dir():
        parser.error(f"input directory does not exist: {root}")

    files = input_files(root)
    failed = False

    try:
        with output.open("ab") as destination, ThreadPoolExecutor(max_jobs) as pool:
            pending = {}

            def submit_next():
                path = next(files, None)
                if path is not None:
                    future = pool.submit(run_one, path, args.per_instance_gib)
                    pending[future] = path
                return path is not None

            for _ in range(max_jobs):
                if not submit_next():
                    break

            while pending:
                completed, _ = wait(pending, return_when=FIRST_COMPLETED)
                for future in completed:
                    path = pending.pop(future)
                    try:
                        result = future.result()
                    except (OSError, RuntimeError) as error:
                        print(f"{str(path)!r}: {error}", file=sys.stderr)
                        failed = True
                    else:
                        fcntl.flock(destination, fcntl.LOCK_EX)
                        try:
                            destination.write(result)
                            destination.flush()
                        finally:
                            fcntl.flock(destination, fcntl.LOCK_UN)
                    submit_next()
    except OSError as error:
        print(error, file=sys.stderr)
        return 1

    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
