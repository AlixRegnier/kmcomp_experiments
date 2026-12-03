#!/bin/bash

source vars.sh

EXP_NAME="query_kmindex"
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
echo "Starting"

#Indexes
for index in ecoli senterica humangut; do
	RUN_DIR="${index}_RUNDIR"
	RUN_DIR="${!RUN_DIR}"

	INDEX_DIR="${RUN_DIR}_index"

	echo "Run dir: ${RUN_DIR}"

	TOOL=$KMINDEX
	for size in 32 64 128 256 512 1024 2048 4096 8192; do
		echo "Block size: ${size}"
		echo "Loading matrices..."
		load_compressed "$RUN_DIR" "${size}kb"
		echo "Matrices loaded"

		for n in 150 150000; do
			echo "Query size=${n}"
			echo "Repeating (x20)"
			for i in {0..19}; do
				OUTPUT=$TMP_DIR/${index}_query_result_${n}_${size}_${i}
				OUTPUT2=$TMP_DIR/${index}_query2_result_${n}_${size}_${i}
				QUERY=$EXP_DIR/query/$lowercase_index/f${n}nt_$i.fasta

				#Avoid repeating queries on uncompressed index
				if [ $size -eq 32 ]; then
					export MEASURED_LOGFILE="$LOG_DIR/${index}_query_f${n}_${size}_${i}_uncompressed.txt"
					export MEASURED_USAGEFILE="$USG_DIR/${index}_query_f${n}_${size}_${i}_uncompressed.json"
					drop_caches
					monitor_cmd $TOOL query -i $INDEX_DIR --uncompressed -z 6 -n index_${index} -o ${OUTPUT}_uncompressed -q $QUERY -t $CPUS --fast

					export MEASURED_LOGFILE="$LOG_DIR/${index}_query2_f${n}_${size}_${i}_uncompressed.txt"
					export MEASURED_USAGEFILE="$USG_DIR/${index}_query2_f${n}_${size}_${i}_uncompressed.json"
					drop_caches
					monitor_cmd $TOOL query2 -i $INDEX_DIR --uncompressed -z 6 -n index_${index} -o ${OUTPUT2}_uncompressed -q $QUERY -t $CPUS
				fi

				export MEASURED_LOGFILE="$LOG_DIR/${index}_query2_f${n}_${size}_${i}.txt"
				export MEASURED_USAGEFILE="$USG_DIR/${index}_query2_f${n}_${size}_${i}.json"
				drop_caches
				monitor_cmd $TOOL query2 -i $INDEX_DIR -z 6 -n index_${index} -o $OUTPUT2 -q $QUERY -t $CPUS
			done
		done
	done
done

echo "Done!"

date
