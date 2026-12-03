import sys
from pathlib import Path
from typing import List
from random import sample, randint
from multiprocessing import Pool
import pickle

class SeqLoc:
    def __init__(self, file : str, begin=None, end=None):
        self.file = file
        self.size = 0
        self.begin = begin
        self.end = end
        self.id = None

        if begin is not None and end is not None and begin > end:
            raise

    def read_from_fd(self, fd) -> str:
        fd.seek(self.begin)
        return fd.read(self.end - self.begin).replace("\n", "").strip()

    def read(self) -> str:
        with open(self.file, "r") as f:
            return self.read_from_fd(f)


if len(sys.argv) <= 1 or len(sys.argv) > 6:
    print("Usage: sample_dataset_sequences <fof> <size> [n=1] [out_prefix=''] [tmp_save]")
    exit(2)

path = sys.argv[1]
seq_size = int(sys.argv[2])

n = 1
if len(sys.argv) >= 4:
    n = int(sys.argv[3])

prefix = "seq"
if len(sys.argv) >= 5:
    prefix = sys.argv[4]

pkl = None
if len(sys.argv) >= 6:
    try:
        with open(sys.argv[5], "rb") as f:
            pkl = pickle.load(f)
    except:
        print(f"Couldn't find '{sys.argv[5]}', program will index sequences and store them in it.")

def list_files(path : str, ext : List[str]):
    files = []

    def __recurse(subpath : Path | str):
        p = Path(subpath)
        for entry in p.iterdir():
            if entry.is_dir():
                __recurse(entry)
            elif entry.is_file() and entry.suffix in ext:
                files.append(str(entry))

    __recurse(path)
    return files

def index_sequences(path : str):
    subsequences_indices = []

    with open(path, "r") as f:
        current_pos = 0
        for line in f:
            current_pos += len(line)
            if line.startswith(">"):
                if len(subsequences_indices) > 0:
                    subsequences_indices[-1].end = current_pos - len(line)
                subsequences_indices.append(SeqLoc(path, begin=current_pos))

        if len(subsequences_indices) > 0:
            subsequences_indices[-1].end = current_pos-1 #Add EOF position

        for s in subsequences_indices:
            s.size = len(s.read_from_fd(f))
    return subsequences_indices

#List fasta files in subdirectories
files = []
with open(path, "r") as f:
	for entry in f:
		files.append(entry.strip())

#files = list_files(path, [".fna",".fa",".fasta"])

#Locate sequences in fasta files
seqs = []

def process_seq(seq : SeqLoc):
    with open(f"{prefix}_{seq.id}.fasta", "w") as out_fasta:
        out_fasta.write(f">sampled_seq_{seq.id}\n")
        s = seq.read()
        #Select a random window of 'seq_size' nucleotides
        s = s[seq.size - seq_size - randint(0, seq.size - seq_size):][:seq_size]
        out_fasta.write(f"{s}\n")

with Pool() as p:

    if pkl is None:
        seqs = [seq for locs in p.map(index_sequences, files) for seq in locs]

        if len(sys.argv) >= 6:
            with open(sys.argv[5], "wb") as f:
                pickle.dump(seqs, f)
    else:
        seqs = pkl

    #Filter out all sequences that do not contain big enough sequences
    filtered_seqs = [ seq for seq in seqs if seq.size >= seq_size ]

    nb_remaining_files = len({seq.file for seq in seqs})

    print(f"Nb sequences after size filtering: {len(filtered_seqs)}/{len(seqs)}")
    print(f"Nb FASTA files after size filtering: {nb_remaining_files}/{len(files)}")

    if len(filtered_seqs) == 0:
        raise Exception("[ERROR] Insufficient number of sequences")

    if len(filtered_seqs) < n:
        X = ((n + len(filtered_seqs) - 1) // len(filtered_seqs) - 1)
        print(f"[WARNING] As the number of filtered sequences is below the number of requested sequence, sequences from which are sampled subsequences will be cloned (x{X})")
        x = filtered_seqs[:]

        for _ in range(X):
            filtered_seqs.extend(x)

    sampled_seqs = sorted(sample(filtered_seqs, n), key=lambda x: x.file)

    #Give id
    for i in range(len(sampled_seqs)):
        sampled_seqs[i].id = i

    p.map(process_seq, sampled_seqs)

