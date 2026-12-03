#!/bin/bash

source ../../../vars.sh

ulimit -n 500000

FALSE_POSITIVE=0.25 #Probability that a bit set to 1 is a false positive
NB_PART=256
NB_KMERS=2097152 #GUT_GENOME030341.fna (span ceiled power of 2)
BF_SIZE=$(echo "-${NB_KMERS} / l(1 - ${FALSE_POSITIVE})" | bc -l) #Size of Bloom filters (calculated from NB_KMERS and FALSE_POSITIVE)
BF_SIZE=${BF_SIZE%.*} #Floor value by removing decimals
CPUS=32
HARD_MIN=1

echo "Bloom filter size: $BF_SIZE"

FOF=../../fof/humangut_kmindex.fof
NB_SAMPLES=$(cat $FOF | wc -l)
STEP=12500
NB_SUB=$((($NB_SAMPLES + $STEP - 1) / $STEP))
SUB_INDEXES="humangut1"

head -n $STEP $FOF > part1.fof

i=2
while [ $i -le $NB_SUB ]; do
	OFFSET=$((($i - 1) * $STEP + 1))
	echo "$OFFSET part$i"
	tail -n +$OFFSET $FOF | head -n $STEP > part$i.fof
	SUB_INDEXES="$SUB_INDEXES,humangut$i"
	i=$(($i + 1))
done

echo "run1..."
MEASURED_USAGEFILE="./kmindex_build_r1.json"
MEASURED_LOGFILE="./kmindex_build_r1.log"
monitor_cmd $KMINDEX build -i index -f part1.fof -d dir1 -r humangut1 -k 25 --hard-min $HARD_MIN --nb-partitions $NB_PART --bloom-size $BF_SIZE -t $CPUS --cpr --km-path $KMTRICKS

for i in $(seq 2 $NB_SUB); do
	echo "run$i..."
	MEASURED_USAGEFILE="./kmindex_build_r$i.json"
	MEASURED_LOGFILE="./kmindex_build_r$i.log"
	monitor_cmd $KMINDEX build -i index -f part$i.fof -d dir$i -r humangut$i -k 25 --hard-min $HARD_MIN --from humangut1 -t $CPUS --cpr --km-path $KMTRICKS
done

echo "merge..."
MEASURED_USAGEFILE="./kmindex_build_merge.json"
MEASURED_LOGFILE="./kmindex_build_merge.log"
monitor_cmd $KMINDEX merge -i index -n index_humangut -p run -m $SUB_INDEXES -d -t $CPUS


