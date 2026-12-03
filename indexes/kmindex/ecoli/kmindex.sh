#!/bin/bash

source ../../../vars.sh

ulimit -n 500000
MEASURED_USAGEFILE=./build_usage_bis.json
MEASURED_LOGFILE=./build_bis.log

FOF=../../fof/ecoli_kmindex.fof
FALSE_POSITIVE=0.25 #Probability that a bit set to 1 is a false positive
NB_KMERS=8388608 #GCA_001055105.1_ASM105510v1.fna (span ceil power of 2)
BF_SIZE=$(echo "-${NB_KMERS} / l(1 - ${FALSE_POSITIVE})" | bc -l) #Size of Bloom filters (calculated from NB_KMERS and FALSE_POSITIVE)
BF_SIZE=${BF_SIZE%.*} #Floor value by removing decimals
HARD_MIN=1
CPUS=32

echo "Bloom filter size: $BF_SIZE"
MEASURED_USAGEFILE="./kmindex_build_bis.json"
MEASURED_LOGFILE="./kmindex_build_bis.log"
monitor_cmd $KMINDEX build -i index -f $FOF --km-path $KMTRICKS -d run -r index_ecoli -k 25 --hard-min $HARD_MIN --nb-partitions 256 --bloom-size $BF_SIZE -t $CPUS --cpr
