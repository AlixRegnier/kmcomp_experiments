#!/bin/bash

for index in ecoli senterica humangut; do
	for indexer in kmindex fulgor metagraph; do
		echo $indexer $index
		(cd ./$indexer/$index; bash $indexer.sh)
	done
done
