#!/bin/bash

source vars.sh

EXP_NAME="query_metagraph"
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

mkdir -p $EXP_DIR/query

#Indexes
for index in ecoli humangut; do #Senterica couldn't be indexed by Metagraph
	INDEX_DIR="$INDEXES_DIR/metagraph/$index"
	ANNOTATION_FILE="$INDEX_DIR/annotation_relaxed.row_diff_brwt.annodbg"

	echo "Run dir: ${INDEX_DIR}"

	TOOL=$METAGRAPH
	for n in 150 150000; do
		echo "Query size=${n}"
		echo "Repeating (x20)"
		for i in {0..19}; do
			#Random query
			QUERY=$EXP_DIR/query/$index/f${n}nt_$i.fasta

			OUTPUT=$TMP_DIR/${index}_query_result_${n}_${i}_random_uncompressed.tsv
			export MEASURED_LOGFILE="$LOG_DIR/${index}_query_f${n}_${i}_random_uncompressed.txt"
			export MEASURED_USAGEFILE="$USG_DIR/${index}_query_f${n}_${i}_random_uncompressed.json"
			drop_caches
			monitor_cmd $TOOL query -i $INDEX_DIR/graph.dbg -a $ANNOTATION_FILE -p $CPUS --query-mode matches --min-kmers-fraction-label 0 $QUERY > $OUTPUT

			OUTPUT=$TMP_DIR/${index}_query_result_${n}_${i}_random_md.tsv
			export MEASURED_LOGFILE="$LOG_DIR/${index}_query_f${n}_${i}_random_md.txt"
			export MEASURED_USAGEFILE="$USG_DIR/${index}_query_f${n}_${i}_random_md.json"
			drop_caches
			monitor_cmd $TOOL query -i $INDEX_DIR/graph.dbg -a $ANNOTATION_FILE -p $CPUS --query-mode matches --min-kmers-fraction-label 0 $QUERY > $OUTPUT

			#Randomly sampled query from dataset
			QUERY=$EXP_DIR/query/${index}/f${n}nt_$i.fasta

			OUTPUT=$TMP_DIR/${index}_query_result_${n}_${i}_uncompressed.tsv
			export MEASURED_LOGFILE="$LOG_DIR/${index}_query_f${n}_${i}_uncompressed.txt"
			export MEASURED_USAGEFILE="$USG_DIR/${index}_query_f${n}_${i}_uncompressed.json"
			drop_caches
			monitor_cmd $TOOL query -i $INDEX_DIR/graph.dbg -a $ANNOTATION_FILE -p $CPUS --query-mode matches --min-kmers-fraction-label 0 $QUERY > $OUTPUT

			OUTPUT=$TMP_DIR/${index}_query_result_${n}_${i}_md.tsv
			export MEASURED_LOGFILE="$LOG_DIR/${index}_query_f${n}_${i}_md.txt"
			export MEASURED_USAGEFILE="$USG_DIR/${index}_query_f${n}_${i}_md.json"
			drop_caches
			monitor_cmd $TOOL query -i $INDEX_DIR/graph.dbg -a $ANNOTATION_FILE -p $CPUS --query-mode matches --min-kmers-fraction-label 0 $QUERY > $OUTPUT
		done
	done
done

echo "Done!"

date
