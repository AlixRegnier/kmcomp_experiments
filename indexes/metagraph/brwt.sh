#!/bin/bash

mkdir -p ./rd_brwt

find ./rd_columns -name "*.row_diff.annodbg" | $METAGRAPH transform_anno -p $CPUS \
                                                --anno-type row_diff_brwt \
                                                -i graph.dbg --mem-cap-gb $MAX_MEMORY -o ./rd_brwt/out \
                                                --greedy

#Relax BRWT
$METAGRAPH relax_brwt -p $CPUS \
                    --relax-arity 32 \
                     -o annotation_relaxed \
                     ./rd_brwt/out.row_diff_brwt.annodbg
