# Status

## Session 6 — 2026-12-30 (Phase 1, part 1)

**Progress: ≈ 17%** of the full analysis (through the AN).

**Done**
- S5_task04: **Track A skims complete** (new `03_skims/`): 0.93 TB (background 0.75, signal 0.16, data 0.02) in `/groups/cjessop/users/jkil/darkhiggs/skims_run2/`. All datasets match DAS event counts.
  - **Cuts:** golden JSON, MET filters, trigger, recoil > 230 GeV in any channel, ≥ 1 AK8 jet with mass > 40 GeV. Tighter than the README plan (recoil > 200); halves the size.
  - Lepton/photon/b vetoes, Δφ and HEM left for Stage 2: the CRs and QCD sideband need those events. Systematics also in Stage 2, so skims are not multiplied.
  - Four 2016B "ver1" datasets left out: no golden events.
  - **Cutflows** stored in every skim file, but not yet normalized (no cross sections in the repo).
- **Triggers chosen per era** (new `common/triggers.yaml`): active for the full lumi, except two paths missing in 2017B (backups cover it). MET trigger ≈ 95% efficient at 250–300 GeV, ≈ 99% above 400 GeV (FullSim signal).
  - 2016–17 e/ee CRs: drop SinglePhoton events that also fired an electron trigger, else double counted.
- Proxy valid until ≈ 2027-01-06.

**Running**: nothing.

**Next**
- S6_task01 (= S5_task04): Add bg cross sections, then make the first normalized cutflows.
- S6_task02 (= S5_task01): Get the 2016 lumi uncertainty and year-to-year correlations from the LUM POG.
- S6_task03: Start Phase 3: Stage-2 ntuples with corrections, vetoes and CR definitions. Merge `ms500` with `ms400` here (still separate in the skims).
- S6_task04: Start Phase 2: private 13.6 TeV signal, validated against one UL point first.

**Open questions**
- W+jets: the two sample sets overlap above 250 GeV. Stitch or choose one? Needed for S6_task01; both are skimmed.

## Session 5 — 2026-11-28 → 12-12 (Phase 0, part 4)

**Progress: ≈ 8%** of the full analysis (through the AN).

**Done**
- S4_task01: **UL signal NANO complete**: all 75 datasets match MiniAOD event counts (new `check_events.py`). The last job waited two weeks for its only input copy to become readable.
- S4_task02: **Lumi** computed with brilcalc (`lumi.py` → `lumi_run2.yaml`):

  | Era | UL16APV | UL16 | UL17 | UL18 | Total |
  |---|---|---|---|---|---|
  | fb⁻¹ | 19.5 | 16.8 | 42.1 | 59.6 | 137.9 |
  | vs usual UL values | −0.1% | 0.0% | **+1.4%** | **−0.5%** | +0.2% |

  The 2017/18 differences come from the newer lumi calibration in the current normtag.
  - **MET v15 "−4%" explained:** one 2016B dataset has a different name and was missed by the DAS query. Fixed; MET now matches v9.
- S4_task03: **Scan points parsed** (new `scan_points.py` → `scan_points_run2.csv`): 13 scans, ≈ 1300 points, ≈ 150 k events per point; m_Z′ 500–3500 GeV, m_χ 100–1700 GeV.
  - **`ms500` scans are really m_s = 400 GeV**; no UL m_s = 500 scan exists.
  - **WW `ms183` UL18 is essentially missing** (1 point); UL16/17 are complete.
- S4_task04: **McM cards: benchmark confirmed** (new `mcm_cards.py` → `signal_gen_run2.yaml`): all signal is LO MadGraph with **g_q = 0.25, g_χ = 1.0, θ = 0.01**.
  - **`ms500` root cause:** its generator setup was copied from `ms400`, so it is an independent second `ms400` sample.
  - **No LHE scale/PDF weights** in the signal; only parton-shower weights.
  - A fragment typo leaves the χ mass unset in Pythia; no effect expected.
- S4_task05: **Gen-level topology map** (new `gen_topology.py`; maps in `02_signal/results/`): the s is only moderately boosted (median p_T 300–550 GeV, nearly flat in m_Z′). All 4 quarks fit in one AK8 jet for ≤ 45% of 4q events, and the split topology adds ≤ 25% (only for m_s ≳ 300 GeV). With ≥ 3 of 4 quarks in the AK8 jet (GloParT3 3q class) it is 20–80%, as much as a full AK15 jet.
  - The planned split cut ΔR(J₁,J₂) < 1.6 loses 30–40% of split events at m_s ≈ 400 GeV; < 2.0 keeps ≥ 90%.
- S5_task01: **Lumi values decided: current normtag** (137.9 fb⁻¹). 2017/18 match the new legacy CMS measurement (arXiv:2606.26832); uncertainty ≈ 0.8% for each of those years, 0.73% for full Run 2.
- S5_task02: **Decided: merge `ms500` with `ms400`** as one m_s = 400 GeV sample (to apply in the skimmer): no shared events, same mass points, weights and GenMET shapes. Doubles stats to ≈ 98 k events per point and era.
  - Normalize by the summed `sumw` of both scans. Never remove duplicates by event number: both scans reuse the same numbers for different events.
- S5_task03: **M/S design updated in the README** from the topology map: merged = AK8 jet with 4 or 3 quarks (4q + 3q tagger; AK15 brings nothing extra and has no tagger); split cut loosened to ΔR(J₁,J₂) < 2.0, relevant for m_s ≳ 300 GeV.
- S4_task06: Combine v10 + CombineHarvester built in `external/`.
- NANO output moved to `/groups/cjessop/users/jkil/darkhiggs/nano_ul/`.
- Proxy renewed; valid until ≈ 12-20.

**Running**: nothing.

**Next**
- S5_task01: Decide the lumi values (current normtag or the usual UL values) and their uncertainties. ⏳ Values decided; 2016 uncertainty and year-to-year correlations still needed from the LUM POG.
- S5_task02: `ms500` scans: check they share no events with `ms400`, then merge or drop. ✅
- S5_task03: Update the M/S design in the README from the topology map: merged = AK8 with the 4q + 3q tagger; loosen the split ΔR(J₁,J₂) cut. ✅
- S5_task04: Start Phase 1: Track A skimmer and first cutflows. ⏳ Skims done; cutflows still need cross sections.

**Open questions**
- WW `ms183` has no usable UL18: scale UL16+17 to the full Run 2 lumi, or request the missing production?
- No LHE weights in the signal: private MadGraph reweighting for scale/PDF uncertainties, or a flat prescription?
- No m_s = 500 GeV UL scan: request it, or limit the reach to 400 GeV?

## Session 4 — 2026-11-26 (Phase 0, part 3)

**Done**
- Cluster 1987287 (FastSim scan NANO): 3240/3242 jobs done. Per-dataset NANO vs MiniAOD event check (75 datasets): 71 match.
- **Bug:** when every redirector failed mid-file, `nano_job.sh` exited 1 but left the partial `out.root`, which condor transferred as the final output. Two files hit (xrootd read timeouts at T2_IT_Pisa/Bari): UL17 WW `scanZpChi_ms183` `3796ED77…` (60300/64000 events), UL17 ZZ `scanZpChi_ms200` `BD4A5014…` (900/64000). `nano_job.sh` now deletes the output on failure, so the job goes on hold instead. Partial files deleted; jobs resubmitted as cluster **1987811** (`retry.sub`/`retry.jobs`).
- Released 1987287.1638 (UL18 WW `scanZpChi_ms500`, held since 11-24: input open timed out at all three redirectors).
- Proxy renewed (valid until ≈ 2026-11-30 09:00 EST).

**Running**: 1987287.1638, 1987287.3170 (UL17 ZZ `scanZps`, slow at ≈ 2.5 ev/s), 1987811.0–1.

**Next**
- S4_task01: When these 4 jobs finish, rerun the per-dataset event check (expect 75/75). ✅
- S4_task02: Lumi (brilcalc). ✅
- S4_task03: `GenModel` scan-point parsing. ✅
- S4_task04: McM cards. ✅
- S4_task05: Gen-level s-boost / ΔR(V,V) study. ✅
- S4_task06: Combine v10 build (condor job, ≥ 8 GB). ✅

## Session 3 — 2026-11-21 (Phase 0, part 2)

**Done**
- Repo committed and pushed to `github.com/raykil/run3-darkhiggs-vv` (`main`).
- `02_signal/`: private UL NanoAODv15 signal chain (D4): `nano_job.sh` (cmsDriver from McM `NPS-RunIISummer20UL16NanoAODAPVv15-00001`, per-era GTs from the central UL16/17/18 v15 requests), `submit_nano.py` (one condor job per MiniAOD file), `compare_nano.py`.
- **Closure:** private NANO on UL16APV `DarkHiggsToWW_mZp1000_ms200` MiniAOD vs central v15, 300 events: 1717/1720 branches bit-identical; only jet `area` differs (random ghosts).
- FastSim test (UL18 `scanZpChi_ms161`, `--fast`, 300 events): runs; GloParT3 and `GenModel_*` present. **No `HLT_*`/`L1_*`/`TrigObj`/`L1PreFiringWeight`**: the UL FastSim MiniAOD has no trigger simulation (central v9 FastSim NANO also has none).
- First submission (cluster 1987284) removed: all 9 UL17 `DarkHiggsToWW_mZp1000_ms200` jobs failed to open input via `cmsxrootd.fnal.gov` (site behind it refused, file readable elsewhere). `nano_job.sh` now retries via the global and EU redirectors; resubmitted as 1987285, which failed TLS auth at UNL/UCL (stale worker CA certs); `nano_job.sh` now uses the OASIS CA certs from /cvmfs; resubmitted as 1987286.
- **Fixed-point NANO done** (cluster 1987286): 360/360 jobs OK; 36/36 datasets with NANO events = MiniAOD events (3.57 M events, 9.2 GB) in `/groups/cjessop/users/jkil/darkhiggs/nano_ul/<dataset>/<era>/`.

**Production scope** (UL16/17/18; UL16APV fixed points are central v15, scans have no UL16APV):

| Set | Datasets | Jobs | Events | MiniAOD in | NANO out (≈ 2.5 kB/ev) | CPU (0.29 s/ev) |
|---|---|---|---|---|---|---|
| Fixed points (FullSim) | 36 | 360 | 3.6 M | 0.2 TB | 9 GB | ≈ 0.3 k core-h |
| Scans (FastSim, 0.45 s/ev) | 39 | 3242 | 184 M | 7.2 TB | 460 GB | ≈ 23 k core-h |

**Running**: condor cluster **1987287**, FastSim scan NANO (user-approved), 3242 jobs capped at 75 × 4 cores (`max_materialize`), ≈ 4 days (first job: 16k events in 39 min, 6.9 ev/s per job, output 2.2 kB/ev, all events + GloParT3 + 62 `GenModel_*` branches) → `/groups/cjessop/users/jkil/darkhiggs/nano_ul/` (task `scans.jobs`/`scans.sub`; fixed points in `fixed.*`). **Proxy expires 2026-11-24 ≈ 07:46 EST**: user must renew (`voms-proxy-init --voms cms --valid 192:00`) before then.

**Next**
- Check cluster 1987287 (first FastSim output, then per-dataset event counts vs MiniAOD). ✅
- Lumi (brilcalc). ✅
- `GenModel` scan-point parsing.
- McM cards.
- Gen-level s-boost / ΔR(V,V) study.
- Combine v10 build (condor job, ≥ 8 GB). ✅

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
- D1 approved: Track A on UL NanoAODv15. Plan the private signal NANO step (cmsDriver from a central UL v15 request); ask before condor submission. ✅
- Lumi (brilcalc). ✅
- `GenModel` scan-point parsing.
- McM cards.
- Gen-level s-boost / ΔR(V,V) study.
- Combine v10 build (condor job, ≥ 8 GB). ✅

**Open questions**
- FastSim scans have no trigger bits: apply the measured p_T^miss-trigger efficiency (vs U) as a weight, and FastSim-vs-FullSim corrections from the fixed points. UL16/17 scans also need L1 prefiring weights from the jet/photon maps.
- MET v15 has 852 M events vs 888 M in v9 (−4%); check per-era completeness against the golden JSON with brilcalc.
- `WJetsToLNu_Pt-*` vs `LHEFilterPtW-*` overlap in 250–∞: stitch or choose one. Both are kept as separate groups in `samples_run2.yaml`.
- Run 3: no 2025 MC in DAS (2024 MC used for 2025, D3). Is Run2025B in the golden JSON?
- Run 3 data volume (40 TB of NanoAOD) makes the trigger-bit-first Stage-1 skim essential.
