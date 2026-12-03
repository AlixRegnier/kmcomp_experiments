#!/usr/bin/bash
set -euo pipefail

# Usage:
#   ./build_metagraph.sh fasta_files.txt output_dir [k] [threads]
#
# Example:
#   ./build_metagraph.sh fasta_files.txt metagraph_index 31 16

FOF="${1:?Usage: $0 fasta_files.txt output_dir min_kmer_abundance [k] [threads]}"
OUTDIR="${2:?Usage: $0 fasta_files.txt output_dir min_kmer_abundance [k] [threads]}"
MIN_ABUNDANCE="${3:?Usage: $0 fasta_files.txt output_dir min_kmer_abundance [k] [threads]}"
K="${4:-31}"
THREADS="${5:-8}"

mkdir -p "$OUTDIR"

GRAPH_BASE="${OUTDIR}/graph"
ANNO_BASE="${OUTDIR}/annotation"

echo "FOF: $FOF"
echo "Number of samples in FOF: $(cat $FOF | wc -l)"
echo "Minimum abundance: $MIN_ABUNDANCE"
echo "k-mer size: $K"
echo "Threads: $THREADS"

###############################################################################
# 1. Build the de Bruijn graph
###############################################################################

echo "Building MetaGraph graph..."

cat $FOF | $METAGRAPH build \
    -p "$THREADS" \
    -k "$K" \
    --min-count "$MIN_ABUNDANCE" \
    --mode canonical \
    -o "$GRAPH_BASE"

###############################################################################
# 2. Build binary file-level annotations
###############################################################################

echo "Building file-level presence/absence annotation..."

cat $FOF | $METAGRAPH annotate \
    -p "$THREADS" \
    -i "${GRAPH_BASE}.dbg" \
    --anno-filename \
    -o "$ANNO_BASE"

echo "Build done"
