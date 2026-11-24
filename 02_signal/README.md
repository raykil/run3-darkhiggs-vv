# 02_signal

**Purpose:** signal simulation (AN: Signal model and simulation). Track A: private UL NanoAODv15 from central MiniAODv2 (D1), with the cmsDriver of the central UL v15 requests (`CMSSW_15_0_15_patch4`; FastSim scans add `--fast`). Track B private 13.6 TeV production comes later.

**Inputs → outputs:** `common/samples_run2.yaml` (signal `*_mini`, UL16/17/18) → `<outdir>/<primary dataset>/<era>/*.root`, one NANO file per MiniAOD file.

**Commands**
```bash
# closure: private NANO on a UL16APV fixed point vs the central v15 NANO of the same MiniAOD
X=root://cmsxrootd.fnal.gov//store/mc
cmssw-el8 --command-to-run 02_signal/nano_job.sh UL16APV 0 \
  /store/mc/RunIISummer20UL16MiniAODAPVv2/DarkHiggsToWW_mZp1000_ms200_mChi200_TuneCP5_13TeV-madgraph_pythia8/MINIAODSIM/106X_mcRun2_asymptotic_preVFP_v11-v4/2820000/4994B03C-8142-CB40-8B49-9DDCEFDFC8BF.root \
  $PWD/private.root 300
env/bin/python 02_signal/compare_nano.py private.root \
  $X/RunIISummer20UL16NanoAODAPVv15/DarkHiggsToWW_mZp1000_ms200_mChi200_TuneCP5_13TeV-madgraph_pythia8/NANOAODSIM/150X_mcRun2_asymptotic_preVFP_v1-v4/2820000/{3f8a1a0a-9fe7-499d-8895-82b5169022c1,25c21722-a19f-45ac-9338-c3372c986e7e}.root

# production (one condor job per MiniAOD file); --match _mZp selects the fixed points only
env/bin/python 02_signal/submit_nano.py <outdir> fixed --match _mZp
env/bin/python 02_signal/submit_nano.py <outdir> scans --match _scan --max-jobs 75   # 300 cores
condor_submit <outdir>/<name>.sub
```
