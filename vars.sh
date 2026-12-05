#!/bin/bash

export KMCOMP_GIT=https://github.com/AlixRegnier/kmcomp.git

#Variable, use needs to give
export KMINDEX=/path/to/kmindex/binary
export KMTRICKS=/path/to/kmtricks/binary
export FULGOR=/path/to/fulgor/binary
export METAGRAPH=/path/to/metagraph/binary

#Expecting an absolute path
export SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export APPTAINER_IMAGE=$SCRIPT_DIR/container.sif

export CPUS=32
export REF_MATRIX=matrix_1.cmbf

#Runs dirs
INDEXES_DIR=$SCRIPT_DIR/indexes
mkdir -p $INDEXES_DIR
mkdir -p $INDEXES_DIR/kmindex
mkdir -p $INDEXES_DIR/fulgor
mkdir -p $INDEXES_DIR/metagraph

#Path given to apptainer to mount them (enable access to these paths)
#export APPTAINER_BIND_DIRS=$(dirname $KMINDEX),$SCRIPT_DIR,$INDEXES_DIR

export EXP_DIR=.
export QRY_DIR=./query

export KMCOMP_DIR=$SCRIPT_DIR/kmcomp
export KMCOMP_EXEC=$SCRIPT_DIR/kmcomp/v0.2/kmcomp/build/kmcomp

#Metagraph
export MAX_MEMORY=1023

drop_caches()
{
	echo "Dropping caches..."
	sudo systemctl start drop_cache.service
	echo "Caches dropped (RAM + inodes)"
}

export MEASURED_LOGFILE="logs.txt"
export MEASURED_USAGEFILE="usage.txt"

monitor_cmd() {
    local time_output

    # Run the command with /usr/bin/time and capture its output
    echo "Timed command: $@" > "$MEASURED_LOGFILE"
    time_output=$(/usr/bin/time -f "%e %M" "$@" 2>&1 >> "$MEASURED_LOGFILE" | tail -n 1 | sed 's/.*\r//')

    # Extract wall time and RSS memory from the output
    export MEASURED_WALL_TIME=$(echo "$time_output" | cut -f1 -d' ')
    export MEASURED_RSS_MEMORY=$(echo "$time_output" | cut -f2 -d' ')
    export MEASURED_COMMAND="$@"

    # Write out usage values
    echo -e "{\n\t\"command\": \"$MEASURED_COMMAND\",\n\t\"time(s)\": $MEASURED_WALL_TIME,\n\t\"memory(KB)\": $MEASURED_RSS_MEMORY\n}" > "$MEASURED_USAGEFILE"
    export MEASURED_WALL_TIME="NaN"
    export MEASURED_RSS_MEMORY="NaN"
    export MEASURED_COMMAND="NaN"

    echo ":: Benchmarking command '$@'"
}

remove_compression_files()
{
	if [ $# -ne 1 ]; then
		echo "remove_compression_files <run_dir>"
		return 2
	fi

	local run_dir="$1"
	echo 'Cleaning compressed files blocks{0..255}(.ef)? in' "'$run_dir/matrices' ..."
	rm -f "$run_dir/compression.cfg"
	rm -f "$run_dir/permutations.bin"
	for i in {0..255}; do
		rm -f "$run_dir/matrices/blocks$i"
		rm -f "$run_dir/matrices/blocks$i.ef"
	done
	echo "Cleaned"
}

measure_size_compressed()
{
	if [ $# -ne 1 ]; then
		echo "measure_size_compressed <dir>"
		return 2
	fi

	local dir="$1"
	local s=0

	echo 'Measuring file size of blocks{0..255}(.ef)? in' "'$dir' ..."

	if [ ! -e $dir ]; then
		echo "'$dir' does not exist"
		return 2
	fi

	for i in {0..255}; do
		s=$(($s + $(stat -c %s "$dir"/blocks$i) + $(stat -c %s "$dir"/blocks$i.ef)))
	done

	echo "Size measured"
	export return_value=$s
}

measure_size_raw()
{
	if [ $# -ne 1 ]; then
		echo "measure_size_raw <dir>"
		return 2
	fi

	local dir="$1"
	local s=0

	echo 'Measuring file size of matrix_{0..255}.cmbf in' "'$dir' ..."
	if [ ! -e $dir ]; then
		echo "'$dir' does not exist"
		return 2
	fi

	for i in {0..255}; do
		s=$(($s + $(stat -c %s "$dir"/matrix_$i.cmbf)))
	done

	echo "Size measured"
	export return_value=$s
}

load_compressed()
{
	if [ $# -ne 2 ]; then
		echo "load_compressed <run_dir> <size>"
		return 2
	fi

	local run_dir="$1"
	local size="$2"

	local dir="$run_dir/matrices/${size}_compressed"

	echo 'Loading compressed blocks{0..255}(.ef)? in' "'$run_dir' ..."
	if [ ! -e $dir ]; then
		echo "'$dir' does not exist"
		return 2
	fi

	for i in {0..255}; do
		cp "$dir/blocks$i" "$run_dir/matrices"
		cp "$dir/blocks$i.ef" "$run_dir/matrices"
		cp "$dir/compression.cfg" "$run_dir/"
	done

	echo "Loaded"
}


load_picompressed()
{
	if [ $# -ne 2 ]; then
		echo "load_picompressed <run_dir> <size>"
		return 2
	fi

	local run_dir="$1"
	local size="$2"

	local dir="$run_dir/matrices/${size}_picompressed"

	echo 'Loading compressed blocks\{0..255\}(.ef)? in' "'$run_dir' ..."
	if [ ! -e dir ]; then
		echo "'$dir' does not exist"
		return 2
	fi

	for i in {0..255}; do
		cp "$dir/blocks$i" "$run_dir/matrices"
		cp "$dir/blocks$i.ef" "$run_dir/matrices"
		cp "$dir/compression.cfg" "$run_dir/"
		cp "$dir/permutations.bin" "$run_dir/"
	done

	echo "Loaded"
}

