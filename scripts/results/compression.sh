#!/bin/bash

source vars.sh

EXP_NAME="compression"
TMP_DIR=$EXP_DIR/tmp_dir/$EXP_NAME
LOG_DIR=$EXP_DIR/logs/$EXP_NAME
USG_DIR=$EXP_DIR/usage/$EXP_NAME
MTC_DIR=$EXP_DIR/metrics/$EXP_NAME


#Make sure directory exists
mkdir -p $TMP_DIR #Temporary
mkdir -p $LOG_DIR #Logs
mkdir -p $USG_DIR #Usage
mkdir -p $MTC_DIR #Metrics


date
echo ":: Starting"
#Indexes
for index in ecoli senterica humangut; do
	RUN_DIR="${index}_RUNDIR"
	RUN_DIR="${!RUN_DIR}"
	echo "Run dir: ${RUN_DIR}"

	SAMPLES=$(cat $RUN_DIR/kmtricks.fof | wc -l)
	echo "Samples: ${SAMPLES}"

	CONFIG=$TMP_DIR/config_${index}.cfg
	echo "Config: ${CONFIG}"

	compressed_size=0

	TOOL=$KMCOMP_DIR/KMCOMP_v0.2/build/kmcomp
	OUTPUT=$TMP_DIR/block_${index}

	echo "Compressing matrices (x16) ..."
	#Compress 16 matrices using permutation
	for i in {0..15}; do
		INPUT=$RUN_DIR/matrices/original/matrix_${i}.cmbf
		OUTPUT=$TMP_DIR/block_${index}_${s}
		export MEASURED_LOGFILE="$LOG_DIR/${index}_${i}.txt"
		export MEASURED_USAGEFILE="$USG_DIR/${index}_${i}.json"
		drop_caches
		monitor_cmd $TOOL -i $INPUT -c $SAMPLES --header 49 -b 65536 -n -j /dev/null -z $OUTPUT --config-path $CONFIG
		compressed_size=$(($compressed_size + $(stat -c "%s" $OUTPUT) + $(stat -c "%s" $OUTPUT.ef)))
		rm $OUTPUT $OUTPUT.ef
	done
	echo "Matrices compressed"

	#Estimate from 1/16 size
	compressed_size=$((16 * $compressed_size))

done #index

echo "Done!"

date
