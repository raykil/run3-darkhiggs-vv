#!/bin/bash
# Combine v10 + CombineHarvester in CMSSW_14_1_0_pre4 (recipe from the Combine docs). Condor job (00_setup/combine.sub) → combine.tar.gz
set -e
export SCRAM_ARCH=el9_amd64_gcc12
source /cvmfs/cms.cern.ch/cmsset_default.sh
scram p CMSSW CMSSW_14_1_0_pre4 && cd CMSSW_14_1_0_pre4/src && eval "$(scram runtime -sh)"
git -c advice.detachedHead=false clone -q --depth 1 -b v10.6.1 https://github.com/cms-analysis/HiggsAnalysis-CombinedLimit.git HiggsAnalysis/CombinedLimit
git -c advice.detachedHead=false clone -q --depth 1 -b v3.1.0 https://github.com/cms-analysis/CombineHarvester.git
scram b -j${NTHREADS:-4}
cd ../.. && tar czf combine.tar.gz --exclude=CMSSW_14_1_0_pre4/tmp CMSSW_14_1_0_pre4
