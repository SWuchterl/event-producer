#!/bin/bash
# usage: submit.sh <scout|offline> [list file] [suffix of the output directory, e.g. _test]
set -e
cd "$(dirname "$0")"; mkdir -p log
case $1 in
  scout)   OS=el9; OUTDIR=ScoutingTrees_v3;;
  offline) OS=el7; OUTDIR=OfflineTrees_v3;;
  *) echo "scout or offline"; exit 1;;
esac
condor_submit submit.jdl KIND=$1 OS=$OS OUTDIR=$OUTDIR LIST=${2:-lists/$1.txt} TAG=$3 -batch-name trees_v3_$1$3
