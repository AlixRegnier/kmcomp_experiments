#!/bin/bash

source ../../../vars.sh

ulimit -n 500000

FALSE_POSITIVE=0.25 #Probability that a bit set to 1 is a false positive
NB_PART=256
NB_KMERS=8388608 #salmonella_enterica__36/SAMN09228820.fa (span ceiled power of 2)
BF_SIZE=$(echo "-${NB_KMERS} / l(1 - ${FALSE_POSITIVE})" | bc -l) #Size of Bloom filters (calculated from NB_KMERS and FALSE_POSITIVE)
BF_SIZE=${BF_SIZE%.*} #Floor value by removing decimals
CPUS=32
HARD_MIN=1

echo "Bloom filter size: $BF_SIZE"

FOF=../../fof/senterica_kmindex.fof
NB_SAMPLES=$(cat $FOF | wc -l)
STEP=12500
NB_SUB=$(($NB_SAMPLES / $STEP))
SUB_INDEXES="senterica1"

head -n $STEP $FOF > part1.fof

i=2
while [ $i -le $NB_SUB ]; do
	OFFSET=$((($i - 1) * $STEP + 1))
	echo "$OFFSET part$i"
	tail -n +$OFFSET /WORKS/aregnier/Exp/SOTAcomparison/fof/senterica_kmindex.fof | head -n $STEP > part$i.fof
	SUB_INDEXES="$SUB_INDEXES,senterica$i"
	i=$(($i + 1))
done

echo "run1..."
MEASURED_USAGEFILE="./kmindex_build_r1.json"
MEASURED_LOGFILE="./kmindex_build_r1.log"
monitor_cmd /WORKS/aregnier/kmindex/kmindex_install/bin/kmindex build -i index -f part1.fof -d dir1 -r senterica1 -k 25 --hard-min $HARD_MIN --nb-partitions $NB_PART --bloom-size $BF_SIZE -t $CPUS --cpr --km-path $KMTRICKS

for i in $(seq 2 $NB_SUB); do
	echo "run$i..."
	MEASURED_USAGEFILE="./kmindex_build_r$i.json"
	MEASURED_LOGFILE="./kmindex_build_r$i.log"
	monitor_cmd /WORKS/aregnier/kmindex/kmindex_install/bin/kmindex build -i index -f part$i.fof -d dir$i -r senterica$i -k 25 --hard-min $HARD_MIN --from senterica1 -t $CPUS --cpr --km-path $KMTRICKS
done

echo "merge..."
MEASURED_USAGEFILE="./kmindex_build_merge.json"
MEASURED_LOGFILE="./kmindex_build_merge.log"
monitor_cmd /WORKS/aregnier/kmindex/kmindex_install/bin/kmindex merge -i index -n index_senterica -p run -m $SUB_INDEXES -d -t $CPUS


