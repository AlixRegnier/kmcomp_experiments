#!/bin/bash

mkdir -p ./rd_columns

for i in {0..2}; do
	find . -name "*.column.annodbg" |
	    $METAGRAPH transform_anno \
	        -p $CPUS \
	        --anno-type row_diff \
	        --row-diff-stage $i \
	        -i graph.dbg \
	        --mem-cap-gb $MAX_MEMORY \
		-o ./rd_columns/out
done
