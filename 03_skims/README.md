# 03_skims

**Purpose:** Stage-1 skims (AN: Event preselection). Keeps events that pass
- the golden JSON (data) and the MET filters
- a trigger of their primary dataset (MC: any trigger; FastSim signal: no trigger simulation, all kept)
- recoil > 230 GeV in any channel (0ℓ, μ, e, γ)
- one AK8 jet with p_T > 230 GeV or two with p_T > 180 GeV, |η| < 2.5, each with mass > 40 GeV (soft-drop or either GloParT3 mass)

Lepton, photon, τ and b vetoes, Δφ and HEM come in Stage 2: the CRs and the QCD sideband need the events they remove.

**Inputs → outputs:** `common/{samples_run2,triggers,lumi_run2}.yaml`, `branches.txt` (kept branches) → `<outdir>/<primary dataset>/<processed dataset>/skim_*.root` with
- `Events`: the kept branches (PF candidates in signal only); trigger paths missing in the input are filled as false; signal gets `mZp`, `mhs`, `mChi` instead of the `GenModel_*` flags
- `cutflow`, `cutflow_weighted`: events and Σ genWeight after each step; the first bin counts all input events
- `Runs` (backgrounds): generator sums, also per LHE scale/PDF variation

**Commands**
```bash
# one file, interactively (ROOT from the LCG view)
echo /store/data/.../file.root > files.txt
03_skims/skim_job.sh UL18 MET files.txt skim.root     # <era> <primary dataset | mc | fastsim> <list> <output>

# production (needs a grid proxy)
env/bin/python 03_skims/submit_skims.py <outdir> data --match '^/(MET|EGamma|Single)'
env/bin/python 03_skims/submit_skims.py <outdir> background --match '^/(?!DarkHiggs).*SIM$'
env/bin/python 03_skims/submit_skims.py <outdir> signal --match DarkHiggs
condor_submit <outdir>/<name>.sub

# events read per dataset vs DAS
env/bin/python 03_skims/check_skims.py <outdir>
```
