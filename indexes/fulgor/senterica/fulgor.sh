#!/bin/bash

source ../../../vars.sh

index=senterica
record=usage_$index.txt

echo "Fulgor 32 threads, 1To max RAM" > $record

echo "Usage fulgor (walltime, memory)" >> $record
/usr/bin/time -f "%E %M" $FULGOR build -l ../../fof/$index.fof -o index -k 31 -m 20 -g 1000 -t 32 1>log_$index.txt 2>>$record
echo "Size index:" >> $record
stat -c %s "index.fur" >> $record

echo "Usage md-fulgor (walltime, memory)" >> $record
/usr/bin/time -f "%E %M" $FULGOR color -i index.fur --meta --diff -t 32 1>>log_md_$index.txt 2>>$record
echo "Size index:" >> $record
stat -c %s "index.mdfur" >> $record

