# Status

## Session 4 — 2026-11-26 (Phase 0, part 3)

**Done**
- Cluster 1987287 (FastSim scan NANO): 3240/3242 jobs done. Per-dataset NANO vs MiniAOD event check (75 datasets): 71 match.
- **Bug:** when every redirector failed mid-file, `nano_job.sh` exited 1 but left the partial `out.root`, which condor transferred as the final output. Two files hit (xrootd read timeouts at T2_IT_Pisa/Bari): UL17 WW `scanZpChi_ms183` `3796ED77…` (60300/64000 events), UL17 ZZ `scanZpChi_ms200` `BD4A5014…` (900/64000). `nano_job.sh` now deletes the output on failure, so the job goes on hold instead. Partial files deleted; jobs resubmitted as cluster **1987811** (`retry.sub`/`retry.jobs`).
- Released 1987287.1638 (UL18 WW `scanZpChi_ms500`, held since 11-24: input open timed out at all three redirectors).
- Proxy renewed (valid until ≈ 2026-11-30 09:00 EST).

**Running**: 1987287.1638, 1987287.3170 (UL17 ZZ `scanZps`, slow at ≈ 2.5 ev/s), 1987811.0–1.

**Next**
- When these 4 jobs finish, rerun the per-dataset event check (expect 75/75).
- Lumi (brilcalc), `GenModel` scan-point parsing, McM cards, gen-level s-boost / ΔR(V,V) study.
- Combine v10 build (condor job, ≥ 8 GB).

## Session 3 — 2026-11-21 (Phase 0, part 2)

**Done**
- Repo committed and pushed to `github.com/raykil/run3-darkhiggs-vv` (`main`).
- `02_signal/`: private UL NanoAODv15 signal chain (D4): `nano_job.sh` (cmsDriver from McM `NPS-RunIISummer20UL16NanoAODAPVv15-00001`, per-era GTs from the central UL16/17/18 v15 requests), `submit_nano.py` (one condor job per MiniAOD file), `compare_nano.py`.
- **Closure:** private NANO on UL16APV `DarkHiggsToWW_mZp1000_ms200` MiniAOD vs central v15, 300 events: 1717/1720 branches bit-identical; only jet `area` differs (random ghosts).
- FastSim test (UL18 `scanZpChi_ms161`, `--fast`, 300 events): runs; GloParT3 and `GenModel_*` present. **No `HLT_*`/`L1_*`/`TrigObj`/`L1PreFiringWeight`**: the UL FastSim MiniAOD has no trigger simulation (central v9 FastSim NANO also has none).
- First submission (cluster 1987284) removed: all 9 UL17 `DarkHiggsToWW_mZp1000_ms200` jobs failed to open input via `cmsxrootd.fnal.gov` (site behind it refused, file readable elsewhere). `nano_job.sh` now retries via the global and EU redirectors; resubmitted as 1987285, which failed TLS auth at UNL/UCL (stale worker CA certs); `nano_job.sh` now uses the OASIS CA certs from /cvmfs; resubmitted as 1987286.
- **Fixed-point NANO done** (cluster 1987286): 360/360 jobs OK; 36/36 datasets with NANO events = MiniAOD events (3.57 M events, 9.2 GB) in `/groups/cjessop/users/jkil/darkhiggs/02_signal/nano_ul/<dataset>/<era>/`.

**Production scope** (UL16/17/18; UL16APV fixed points are central v15, scans have no UL16APV):

| Set | Datasets | Jobs | Events | MiniAOD in | NANO out (≈ 2.5 kB/ev) | CPU (0.29 s/ev) |
|---|---|---|---|---|---|---|
| Fixed points (FullSim) | 36 | 360 | 3.6 M | 0.2 TB | 9 GB | ≈ 0.3 k core-h |
| Scans (FastSim, 0.45 s/ev) | 39 | 3242 | 184 M | 7.2 TB | 460 GB | ≈ 23 k core-h |

**Running**: condor cluster **1987287**, FastSim scan NANO (user-approved), 3242 jobs capped at 75 × 4 cores (`max_materialize`), ≈ 4 days (first job: 16k events in 39 min, 6.9 ev/s per job, output 2.2 kB/ev, all events + GloParT3 + 62 `GenModel_*` branches) → `/groups/cjessop/users/jkil/darkhiggs/02_signal/nano_ul/` (task `scans.jobs`/`scans.sub`; fixed points in `fixed.*`). **Proxy expires 2026-11-24 ≈ 07:46 EST**: user must renew (`voms-proxy-init --voms cms --valid 192:00`) before then.

**Next**
- Check cluster 1987287 (first FastSim output, then per-dataset event counts vs MiniAOD).
- Lumi (brilcalc), `GenModel` scan-point parsing, McM cards, gen-level s-boost / ΔR(V,V) study.
- Combine v10 build (condor job, ≥ 8 GB).

## Session 2 — 2026-11-21 (Phase 0, part 1)

**Done**
- Repo skeleton: `.gitignore`, `00_setup/`, `01_samples/`, `common/`, `docs/`.
- `env/` built from `00_setup/environment.yml` (`00_setup/build_env.sh`); uproot reads over xrootd work.
- `common/samples_run2.yaml`: UL NanoAODv15 data (MET, SingleMuon, SingleElectron, EGamma, SinglePhoton) and signal (v15 where available, else MiniAODv2), with nevents/nfiles/size.
- Backgrounds (D2) for both tracks, plus the Run 3 block (D3). Sample counts and sizes:

  | Track | Data | Background | Signal |
  |---|---|---|---|
  | Run 2 | 64 datasets, 8 TB | 204 datasets (all 4 eras for every group), 19 TB | 99 datasets, 7 TB |
  | Run 3 | 106 datasets (2024 + 2025), 40 TB | 69 datasets (2024 MC), 23 TB | private |

  `make_samples.py` now takes bare PD patterns, query lists and `all_versions`.

**Findings**
- UL signal `scan*` samples are **FastSim** (`FSMiniUL*`); the fixed points are FullSim.
- UL16 **preVFP signal exists only in NanoAODv15** (`RunIISummer20UL16NanoAODAPVv15`, fixed points only); no preVFP NanoAODv9.
- **UL NanoAODv15 reprocessing exists** for data (all eras) and backgrounds (Z(νν), W(ℓν), tt̄ checked), and contains **GloParT3** (`XWW4q`, `XWW3q`, `massCorrX2p`, ...). Signal v15 only for UL16APV; MiniAODv2 exists for all signal, incl. scans.
- No `DarkHiggsToZZ_scanZpChi_ms161` (below ZZ threshold, expected).

**Running**: nothing. Repo not yet committed (user: not yet).

**Next**
- D1 approved: Track A on UL NanoAODv15. Plan the private signal NANO step (cmsDriver from a central UL v15 request); ask before condor submission.
- Lumi (brilcalc), `GenModel` scan-point parsing, McM cards, gen-level s-boost / ΔR(V,V) study.
- Combine v10 build (condor job, ≥ 8 GB).

**Open questions**
- FastSim scans have no trigger bits: apply the measured p_T^miss-trigger efficiency (vs U) as a weight, and FastSim-vs-FullSim corrections from the fixed points. UL16/17 scans also need L1 prefiring weights from the jet/photon maps.
- MET v15 has 852 M events vs 888 M in v9 (−4%); check per-era completeness against the golden JSON with brilcalc.
- `WJetsToLNu_Pt-*` vs `LHEFilterPtW-*` overlap in 250–∞: stitch or choose one. Both are kept as separate groups in `samples_run2.yaml`.
- Run 3: no 2025 MC in DAS (2024 MC used for 2025, D3). Is Run2025B in the golden JSON?
- Run 3 data volume (40 TB of NanoAOD) makes the trigger-bit-first Stage-1 skim essential.
