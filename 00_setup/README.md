# 00_setup

**Purpose:** repo-local software (AN: software appendix).

**Inputs → outputs:** `00_setup/environment.yml` → `env/` (git-ignored)

**Commands**
```bash
00_setup/build_env.sh      # conda env at env/, conda-forge only
# Combine v10.6.1 + CombineHarvester v3.1.0 → external/CMSSW_14_1_0_pre4 (condor, 8 cores)
chmod +x 00_setup/build_combine.sh && mkdir -p external && condor_submit 00_setup/combine.sub
cd external && tar xzf combine.tar.gz && rm combine.tar.gz && cd CMSSW_14_1_0_pre4 && scram b ProjectRename
```
