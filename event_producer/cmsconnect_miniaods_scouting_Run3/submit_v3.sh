#!/bin/bash
# v3 production: more statistics at low pT (100-340 GeV) and high pT (> 3 TeV). Extra arguments go to condor_submit, e.g. -dry-run <file>
set -e
cd "$(dirname "$0")"
mkdir -p log_v3
while read -r njobs seed name; do
    condor_submit jdl/train/submit_v3.jdl PROCNAME=$name BEGINSEED=$seed -batch-name v3_$name "$@" -queue $njobs < /dev/null
done <<EOF
1500 30000 BulkGravitonToHHTo4QGluLTau_PT-100to340_MH-15to300
1500 40000 H3ToHpHmTo4Q_PT-100to340_MH-15to250
2000 50000 BulkGravitonToHHTo4QGluLTau_PT-3000to5500_MH-15to650
300 60000 H3ToHpHmTo4Q_PT-3000to5500_MH-15to650
1800 70000 QCD_PT-4000toInf_TuneCP5_13p6TeV_pythia8
EOF
