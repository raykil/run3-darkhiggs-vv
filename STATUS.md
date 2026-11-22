# Status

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
- MET v15 has 852 M events vs 888 M in v9 (−4%); check per-era completeness against the golden JSON with brilcalc.
- `WJetsToLNu_Pt-*` vs `LHEFilterPtW-*` overlap in 250–∞: stitch or choose one. Both are kept as separate groups in `samples_run2.yaml`.
- Run 3: no 2025 MC in DAS (2024 MC used for 2025, D3). Is Run2025B in the golden JSON?
- Run 3 data volume (40 TB of NanoAOD) makes the trigger-bit-first Stage-1 skim essential.
