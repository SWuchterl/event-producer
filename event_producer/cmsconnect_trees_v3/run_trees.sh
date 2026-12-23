#!/bin/bash

# The full log stays on the worker node; AFS gets the last lines. A failed job copies the full log to EOS.
FULLLOG=$PWD/full.log; LOGOUT=root://eoscms.cern.ch//store/group/cmst3/group/deepjet/ScoutingAK15/logs_failed_v3/$(basename "$3" .root).log.gz
exec 3>&2 > $FULLLOG 2>&1
finish() {
  rc=$?; set +ex
  if [ $rc -eq 0 ]; then tail -n 20 $FULLLOG | cut -c1-300 >&3
  else
    tail -n 200 $FULLLOG | cut -c1-500 >&3; echo "exit code $rc, full log: $LOGOUT" >&3
    gzip -c $FULLLOG > $FULLLOG.gz; xrdcp -s -f $FULLLOG.gz $LOGOUT >&3 2>&3
  fi
}
trap finish EXIT
# usage: run_trees.sh <scout|offline> "<file1;file2;...>" <EOS output file> [cmsRun options]
set -e
KIND=$1; FILES=$2; OUT=$3; shift 3
AREA=root://eoscms.cern.ch//store/group/cmst3/group/deepjet/ScoutingAK15/ntuplizer_v3
if [ "$KIND" == scout ]; then
  export SCRAM_ARCH=el9_amd64_gcc12; REL=CMSSW_15_0_6; CFG=DeepNtuplizerAK15Scout.py; OPTS="addLowLevel=1 addAK8=1 slim=1"
else
  export SCRAM_ARCH=slc7_amd64_gcc700; REL=CMSSW_10_6_30; CFG=DeepNtuplizerAK15.py; OPTS="slim=1"
fi
W=$PWD
source /cvmfs/cms.cern.ch/cmsset_default.sh
retry() { for n in 1 2 3; do "$@" && return 0; echo "failed ($n of 3): $1"; sleep 30; done; return 1; }

retry xrdcp -s -f $AREA/$REL.tgz area.tgz
tar xzf area.tgz; cd $REL/src; scram b ProjectRename > /dev/null; eval $(scram runtime -sh); cd $W

i=0
for f in ${FILES//;/ }; do
  retry cmsRun $CMSSW_BASE/src/DeepNTuples/Ntupler/test/$CFG inputFiles=$f isTrainSample=1 $OPTS "$@"
  mv output*.root raw$i.root; i=$((i+1))
done
if [ $i == 1 ]; then mv raw0.root all.root; else hadd -ff all.root raw*.root; fi
retry xrdcp -s -f all.root $OUT
touch dummy.cc
