#!/bin/bash
# Private UL NanoAODv15 from central MiniAODv2 (D1). cmsDriver copied from McM NPS-RunIISummer20UL16NanoAODAPVv15-00001;
# eras/GTs from the central UL16/17/18 v15 requests. FastSim scans get --fast, as in the central v9 FastSim NANO.
# Runs inside cmssw-el8. Usage: nano_job.sh <UL16APV|UL16|UL17|UL18> <fast 0|1> <input LFN> <output.root> [nevents]
set -e
era=$1 fast=$2 lfn=$3 outfile=$4 nevents=${5:--1}
case $era in
  UL16APV) eras=Run2_2016_HIPM gt=150X_mcRun2_asymptotic_preVFP_v1 ;;
  UL16)    eras=Run2_2016      gt=150X_mcRun2_asymptotic_v1 ;;
  UL17)    eras=Run2_2017      gt=150X_mc2017_realistic_v1 ;;
  UL18)    eras=Run2_2018      gt=150X_mc2018_realistic_v1 ;;
  *) echo "unknown era $era"; exit 1 ;;
esac
[ "$fast" = 1 ] && fastflag=--fast

export X509_CERT_DIR=/cvmfs/oasis.opensciencegrid.org/mis/certificates  # worker /etc/grid-security can be stale
export SCRAM_ARCH=el8_amd64_gcc12
source /cvmfs/cms.cern.ch/cmsset_default.sh
[ -d CMSSW_15_0_15_patch4 ] || scram p CMSSW CMSSW_15_0_15_patch4
pushd CMSSW_15_0_15_patch4/src >/dev/null && eval "$(scram runtime -sh)" && popd >/dev/null

# a site behind one redirector can fail to serve a file that another serves
for redirector in cmsxrootd.fnal.gov cms-xrd-global.cern.ch xrootd-cms.infn.it; do
  cmsDriver.py --era $eras,run2_nanoAOD_106Xv2 $fastflag --step NANO --conditions $gt --mc \
    --customise Configuration/DataProcessing/Utils.addMonitoring --datatier NANOAODSIM --eventcontent NANOAODSIM \
    --filein "root://$redirector/$lfn" --fileout "file:$outfile" -n $nevents --nThreads ${NTHREADS:-1} --python_filename nano_cfg.py --no_exec
  cmsRun nano_cfg.py && exit 0
done
rm -f "$outfile"  # no output → transfer fails → job held, instead of shipping a partial file
exit 1
