#!/bin/bash

for index in ecoli senterica humangut; do
	for indexer in kmindex fulgor metagraph; do
		echo $indexer $index
		(cd ./indexes/$indexer/$index; bash $indexer.sh)
	done

	#Create subdir
	if [ -f ./kmindex/$index/run/matrices/matrix_0.cmbf ]; then
		mkdir ./kmindex/$index/run/matrices/original && cp ./kmindex/$index/run/matrices/*.cmbf ./kmindex/$index/run/matrices/original
	fi
done


