# Decisions

| ID | Date | Decision | Reason |
|---|---|---|---|
| D0 | 2026-11-21 | Run 2 data: standard `*_NanoAODv15` (latest `-vN` only); skip BTV/JME Nano variants and SingleMuon 2017G/H (low-PU runs) | standard reprocessing |
| D1 | 2026-11-21 | Track A on UL NanoAODv15 (GloParT3) instead of v9; signal NanoAODv15 produced privately from central MiniAODv2 (approved by user 2026-11-21) | same tagger in Run 2 and Run 3 (one D_4q, one calibration); removes the ParticleNet-H4q / τ₄/τ₂ fallback in README §3 and §11 |
| D2 | 2026-11-21 | Backgrounds (`common/das_queries.yaml`): V+jets NLO FXFX in V-p_T bins, dropping bins far below U = 250 GeV; γ+jets LO MLM HT-binned (Run 3: PTG > 200) with NLO QCD+EW k-factors; dibosons in exclusive channels without 4Q; nominal tt̄/single top only (variations added with systematics); QCD HT > 200 GeV; SM Higgs = ZH(νν bb̄), WH(ℓν bb̄), tt̄H | NLO G1Jet_LHEGpT exists only in UL NanoAODv9 (conflicts with D1), so γ+jets follows the Run 2 monojet LO + k-factor scheme; fully hadronic dibosons have no genuine p_T^miss |
| D3 | 2026-11-21 | 2025 data from PromptReco (all `-vN`, which are different run ranges); 2024 Summer24 MC used for 2025 until a 2025 MC campaign exists | no 2025 reprocessing or MC in DAS; PromptReco has GloParT3 and the PFMETNoMu triggers (checked on Run2025G) |
| D4 | 2026-11-21 | Private UL NanoAODv15 signal: cmsDriver of the central v15 requests (`CMSSW_15_0_15_patch4`, `run2_nanoAOD_106Xv2`, 150X GTs); FastSim scans add `--fast`; one job per MiniAOD file | closure vs central UL16APV v15: 1717/1720 branches bit-identical (only jet `area`, from random ghosts); no central v15 FastSim exists, so `--fast` follows the central v9 FastSim NANO (NPS-RunIISummer20UL18NanoAODv9-00016) |
