#!/bin/bash

source ../../../vars.sh

#Build
MEASURED_LOGFILE="./build.log"
MEASURED_USAGEFILE="./build_usage.json"
monitor_cmd bash ../build.sh ../../fof/senterica.fof . 1 31 $CPUS

#RowDiff
MEASURED_LOGFILE="./rowdiff.log"
MEASURED_USAGEFILE="./rowdiff_usage.json"
monitor_cmd bash ../rowdiff.sh

#(RowDiff) + BRWT
MEASURED_LOGFILE="./brwt.log"
MEASURED_USAGEFILE="./brwt_usage.json"
monitor_cmd bash ../brwt.sh
