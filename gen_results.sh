#!/bin/bash

source ./vars.sh

for s in compress_kmindex compression reorder subsample epsilon query_fulgor query_kmindex query_metagraph; do
	bash ./scripts/results/${s}.sh
done
