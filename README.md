# Search for dark matter produced with a dark Higgs boson decaying to W⁺W⁻ / ZZ in the fully hadronic final state

**Status:** proposal (session 1, 2026-11-19). No code yet. This README is the analysis plan and the operating manual for the sessions that follow.

| | |
|---|---|
| Signal | q q̄ → Z′ → χχ s (dark-Higgs-strahlung), s → W⁺W⁻ / ZZ → 4 quarks |
| Final state | - Large MET + one 4 or 3-prong FJ + 0 lep, OR<br>- Large MET+ two 2-prong FJ + 0 lep |
| Data | - **Track A:** Run 2 UL (138 fb⁻¹, central signal MC exists). <br>- **Track B:** Run 3 2024–2025 (NanoAODv15, GloParT3; private signal) |
| Key tools | Run 2: ParticleNet / DeepAK8-MD H→4q. Run 3: GloParT3 `XWW4q`/`XWW3q` classes + mass regression<br>Monojet-style simultaneous SR+CR fit with NLO QCD+EW V+jets transfer factors<br>Parametric NN in (m_s, m_Z′) |
| Deliverables | First CMS fully hadronic dark-Higgs → VV limits in the (m_Z′, m_s) and (m_Z′, m_χ) planes; Run 2 + Run 3 combination; relic-density and direct-detection context |

---

## 1. Physics motivation

### 1.1 The dark Higgs model

The model is the two-mediator dark-matter model of Duerr et al. (JHEP 09 (2016) 042; JHEP 04 (2017) 143):
- **χ:** a Majorana dark-matter fermion, charged under a new U(1)′.
- **Z′:** the U(1)′ gauge boson, coupling vectorially to quarks (g_q) and axially to χ (g_χ).
- **s, the dark Higgs:** breaks U(1)′ and gives χ and Z′ their masses. It mixes weakly with the SM Higgs (angle θ), so it decays like a SM-like Higgs of mass m_s. For 160 ≲ m_s ≲ 2m_t the decays are dominantly W⁺W⁻ and ZZ.
- **Production:** q q̄ → Z′(*) → χχ s, with s radiated off χ or off Z′. The invisible χχ system recoils against a boosted s, giving the **mono-s** signature.

Why it matters:
1. **Relic density.** The annihilation χχ → ss (for m_s < m_χ) gives the observed relic abundance for couplings where other constraints are weak.
2. **Evades other probes.** Axial Z′–χ couplings give only spin-dependent, velocity-suppressed direct-detection rates, and mono-jet is weak in this regime. Mono-s is the leading collider probe.
3. **Distinctive signature.** The s mass peak plus p_T^miss is clean compared with mono-jet, even in all-hadronic decays.

Benchmark: g_q = 0.25, g_χ = 1, θ = 0.01, m_χ = 200 GeV, as used by ATLAS and in the CMS UL sample names (`mChi200`). It will be confirmed against the central gridpack cards in Phase 0.

```
 q ──╲                    ╱──────────────── χ
      ●~~~~~~ Z′ ~~~~~~~●
 q̄ ──╱                    ╲──────●───────── χ        (p_T^miss)
                                 ┆ s
                         W/Z ────●──── W/Z           (each V → qq̄: 4-prong jet)
```

### 1.2 Why the fully hadronic channel

- **Largest branching fraction.** B(VV → 4q) ≈ 0.46 (WW) / 0.49 (ZZ). In the central UL `DarkHiggsToWW` sample checked, 43.7% of events have no lepton from W decay.
- **Boost is moderate.** The s recoils against the χχ system, but for p_T^miss > 250 GeV its median p_T is only 300–550 GeV, almost independent of m_Z′ (gen-level study, `02_signal/gen_topology.py`). All four quarks fall inside one AK8 jet in ≤ 45% of 4q events, at least three in 20–80%. For m_s ≳ 300 GeV the two V's also appear as two separate V jets (≤ 25%).
- **Taggers built for this topology.** GloParT3 (Run 3 NanoAODv15) has explicit X→WW→4q and 3q classes and a regressed mass. This tagging did not exist for the ATLAS 2021 result.
- **Data-driven backgrounds.** The backgrounds (Z(νν)+jets, lost-lepton W+jets and tt̄) can be constrained in situ with the CMS monojet control-region machinery.

### 1.3 Status of the field

| Experiment | Data | Channel | Result |
|---|---|---|---|
| ATLAS | 139 fb⁻¹ | s → VV → 4q, 0ℓ (track-assisted jets) | "Dark Higgs scenarios with m_s > 160 GeV are excluded" for the benchmark, over a range of m_Z′ (PRL 126 (2021) 121802, arXiv:2010.06548) |
| ATLAS | 139 fb⁻¹ | s → WW → ℓνqq, 1ℓ | 140 < m_s < 390 GeV excluded for the benchmark (JHEP 07 (2023) 116, arXiv:2211.07175) |
| CMS | 138 fb⁻¹ | s → WW → ℓνqq and 2ℓ2ν (1ℓ, 2ℓ) | improved limits for 160 < m_s < 250 GeV at m_χ = 200 GeV (JHEP 03 (2024) 134, arXiv:2310.12229) |
| **CMS** | — | **s → VV → 4q, 0ℓ** | **no result** |

CMS mono-h(bb̄) (PRD 113 (2026) 092016, arXiv:2601.11330) targets the SM Higgs in Z′-baryonic/2HDM+a models. It is a different signature.

### 1.4 What this analysis adds

- **The first CMS 0ℓ dark-Higgs → VV search**, orthogonal by lepton veto to CMS EXO-21-012. That makes a later CMS-wide combination straightforward.
- **W⁺W⁻ and ZZ both explicit.** Central UL samples exist for both. ZZ → qq̄νν̄ also feeds a single V-jet + p_T^miss topology.
- **Run 3 tagging.** The GloParT3 4-prong and 3-prong classes, the top classes as anti-tag, and `massCorrGeneric` / `massCorrX2p` regression. Branches were checked directly in 2024 JetMET NanoAODv15.
- **Merged (4- and 3-prong) + split topologies.** These cover m_s ≈ 160–400 GeV (the range of the UL scans) down to m_Z′ ≈ 500 GeV.
- **Luminosity.** Run 2 (138 fb⁻¹) plus Run 3 2024–2025 is about 2× the ATLAS 0ℓ dataset.
- **Extension (Phase 9):** a lepton-in-jet ℓνqq category using GloParT3 `XWWqqev`/`XWWqqmv`. It targets the boosted regime where an isolated-lepton selection loses efficiency, and is included only if it beats EXO-21-012 there.

---

## 2. Data and simulation

### 2.1 Data (NanoAOD)

Checked in DAS on 2026-11-19. Luminosities are approximate and will be fixed with brilcalc in Phase 0.

| Track | Period | ≈ L (fb⁻¹) | SR and μ CRs | e and γ CRs | Format |
|---|---|---|---|---|---|
| A | 2016preVFP / 2016postVFP / 2017 / 2018 | 19.5 / 16.8 / 41.5 / 59.8 | MET | SingleElectron (2016–17), EGamma (2018), SinglePhoton | UL NanoAODv9 |
| B | 2024 C–I | ≈ 109 | JetMET0/1 | Muon0/1, EGamma0/1 | `MINIv6NANOv15` |
| B | 2025 | TBC | JetMET (55 NANOAOD datasets in DAS) | Muon, EGamma | v15 (TBC) |
| opt. | 2022–2023 | ≈ 62 | JetMET | Muon, EGamma | v12 only: no GloParT3; ParticleNet-WithMass H4q instead |

**Triggers:**
- **SR and μ CRs:** `HLT_PFMETNoMu120_PFMHTNoMu120_IDTight` (+ `_PFHT60`). Run 3 adds `PFMETNoMu{110…140}_PFMHTNoMu{…}_IDTight_FilterHF`, verified in 2024 data, plus `PFMET{120,140}_PFMHT{…}_IDTight`.
- **e CRs:** single-electron triggers OR'ed with single-photon paths for high p_T.
- **γ CR:** single-photon triggers (`Photon200`, `Photon175` in 2016).
- Exact names per era go in `common/triggers.yaml` in Phase 0.

**Volume:** JetMET, Muon and EGamma are each O(10 TB)/year in Run 3. The Stage-1 skim reads trigger bits and PuppiMET/recoil first and keeps only events with recoil > 200 GeV or a CR-lepton/photon tag.

### 2.2 Signal simulation

**Track A (central, UL16/17/18 NanoAODv9; UL16APV to check):**
- `DarkHiggsTo{WW,ZZ}_mZp{500,1000,3000}_ms{200,300}_mChi200`
- Scans: `DarkHiggsTo{WW,ZZ}_scanZpChi_ms{161,183,200,300,400,500}` and `DarkHiggsTo{WW,ZZ}_scanZps_mChi200`
- Scan points are flagged by `GenModel_*` branches (e.g. `GenModel_DarkHiggsToWW_mZp1000_mhs300_mChi200`).
- W decays are inclusive, verified at generator level.

**Track B (private, 13.6 TeV):**
- The UL gridpack cards (UFO, couplings, run/param cards) are cloned from McM, so the Run 3 signal is the same model at 13.6 TeV.
- Full CMS chain in the RunIII2024Summer24 campaign, with cmsDriver steps copied from a central Summer24 request.
- Coarse grid: m_s ∈ {160, 200, 250, 300, 400, 500} × m_Z′ ∈ {500, 1000, 1500, 2000, 3000, 4000} at m_χ = 200, plus a few m_χ points. About 20–30 k events per point.
- Intermediate points are interpolated with the parametric NN (Section 7.2) and a per-category acceptance interpolation, validated on held-out generated points.
- The private chain is validated first by regenerating one UL point at 13 TeV and comparing it with the central sample.

### 2.3 Background simulation

2024 v15 names are shown. The exact queries for both tracks are in `common/das_queries.yaml`, and the choices are recorded in `docs/decisions.md` (D2).

| Process | Run 3 samples (2024 v15) | Role |
|---|---|---|
| Z(νν)+jets | `Zto2Nu-2Jets_Bin-1J-PTNuNu-*` (FXFX NLO) | dominant SR background; predicted from ℓℓ and γ CRs |
| W(ℓν)+jets | `WtoLNu-2Jets_Bin-1J-PTLNu-*` | lost lepton; 1ℓ CRs |
| DY(ℓℓ)+jets | `DYto2L-2Jets_Bin-MLL-50-PTLL-*` | ℓℓ CRs |
| γ+jets | `GJ-4Jets_Bin-HT-*-PTG-*`, Sherpa `GJ-4Jets-2NLO2LO` | γ CR |
| tt̄, single t | `TTto2L2Nu`, `TTtoLNu2Q`, `TbarWplusto*` | lost lepton, fake 4-prong; top CRs |
| Dibosons | `WZto2Nu2Q`, `ZZto2L2Nu`, `WWto*`, … | Z(νν)V(qq̄): resonant at m_V, below the s window |
| QCD multijet | QCD HT-binned (2024 naming `Bin-HT`) | fake p_T^miss; Δφ sideband |
| SM Higgs | VH, ttH | minor |

**V+jets theory:** V-p_T-dependent NLO EW corrections (and NLO QCD for LO samples), with the correlated uncertainty scheme of Lindert et al. (EPJC 77 (2017) 829), the scheme CMS monojet uses.

---

## 3. Object selection

POG recommendations per era apply. † marks thresholds fixed by optimisation or trigger-plateau studies.

| Object | Selection |
|---|---|
| **Large-R jets** | AK8 PUPPI (`FatJet`), p_T > 200 GeV, \|η\| < 2.5, tight ID<br>Mass: Run 3 GloParT3 regressed (`massCorrGeneric` vs `massCorrX2p`, picked by s-peak resolution); Run 2 m_SD / ParticleNet mass |
| **s candidate, merged (M)** | Leading-D_4q AK8 jet with p_T > 250 GeV †. Jets with 3 of the 4 quarks count: full containment keeps ≤ 45% of signal, 3 of 4 keeps 20–80%, as much as a fully contained AK15 jet (no tagger exists for AK15). |
| **s candidate, split (S)** | Two V-tagged AK8 jets (each with m_reg in the W/Z window) with m_JJ ≈ m_s and ΔR(J₁,J₂) < 2.0 † (keeps ≥ 90% of split signal up to m_s = 400 GeV; 1.6 keeps 60–70% there). Relevant for m_s ≳ 300 GeV. Priority M > S. |
| **AK4 jets** | PUPPI (Run 3) / CHS (Run 2), p_T > 30 GeV, \|η\| < 4.7, tight ID<br>Run 3 jet veto maps; 2018 HEM veto; L1 prefiring weights (2016–17) |
| **b tagging** | AK4 jets with ΔR(j, s-jet) > 0.8 and \|η\| < 2.5<br>DeepJet (Run 2) / UParT (2024+), medium WP<br>Veto in SR and V CRs; ≥ 1 tag in top CRs |
| **Electrons** | Veto: cut-based veto, p_T > 10 GeV<br>CR tight: cut-based tight / MVA WP80, p_T > 40 GeV † |
| **Muons** | Veto: loose ID + loose PF iso, p_T > 10 GeV<br>CR tight: tight ID + tight iso, p_T > 20 GeV |
| **τ_h** | Veto: DeepTau VSjet loose, p_T > 20 GeV, \|η\| < 2.3 |
| **Photons** | Veto: loose ID, p_T > 15 GeV<br>γ CR: tight ID, pixel veto, p_T > 230 GeV, \|η\| < 1.4442 |
| **p_T^miss** | PuppiMET with JEC propagation, plus MET filters |
| **Hadronic recoil** | U = \|p⃗_T^miss + Σ p⃗_T(CR leptons / photon)\|. U equals p_T^miss in the SR. |

**Tagger discriminants:**
- **Run 3, 4-prong:** D_4q = (XWW4q + XWW3q) / (XWW4q + XWW3q + QCD + Σ Top). The X classes are trained on a broad resonance-mass spectrum, so D_4q is approximately mass-decorrelated. The residual correlation is checked with DDT-style maps.
- **Run 3, V tag (split):** GloParT3 `WvsQCD` / `withMass{W,Z}vsQCD`.
- **Run 2:** candidates are ParticleNet `H4qvsQCD`, DeepAK8-MD `H4qvsQCD`, and τ₄/τ₂ with DDT. ParticleNet `W/ZvsQCD` (official UL SFs exist) is used for the split category. None has an explicit 3-prong class, so 3-prong signal acceptance is part of the comparison. The winner is chosen on Asimov limits. Rerunning GloParT3 on UL MiniAOD is a costed option only.

---

## 4. Event selection and cutflow

### 4.1 Signal region (0ℓ)

| # | Requirement | Purpose | Sig. ε | Bkg ε |
|---|---|---|---|---|
| 0 | Golden JSON, MET filters, PV; jet veto maps (Run 3) / HEM (2018) | data quality | — | — |
| 1 | p_T^miss trigger; p_T^miss > 250 GeV † | trigger plateau | TBD | TBD |
| 2 | Veto e, μ, τ_h, γ | lost-lepton, V(ℓ), γ removal; orthogonal to EXO-21-012 | TBD | TBD |
| 3 | No b-tagged AK4 jet away from the s candidate | tt̄ rejection | TBD | TBD |
| 4 | Δφ_min(j₁…₄, p⃗_T^miss) > 0.5; \|PF − Calo p_T^miss\| / U < 0.5 | QCD and noise rejection | TBD | TBD |
| 5 | s candidate: M or S | topology | TBD | TBD |
| 6 | Tagger categories (tight / loose WP of D_4q, or D_V×D_V for S) | S/B | TBD | TBD |
| 7 | m_reco window per m_s hypothesis, or parametric-NN bins | resonance | TBD | TBD |
| 8 | Fit in U bins: 250, 300, 350, 400, 500, 600, 800, 1000, ∞ GeV † | signal extraction | — | — |

### 4.2 Control regions

These use the same hadronic selection (steps 3–7), with U in place of p_T^miss.

| CR | Extra requirement | Constrains |
|---|---|---|
| μμ, ee | 2 tight OS same-flavour leptons, 60 < m_ℓℓ < 120 GeV | Z(νν) via Z(ℓℓ) |
| γ | 1 tight photon p_T > 230 GeV | Z(νν) via γ+jets (high-U statistics) |
| μ, e | 1 tight lepton, m_T < 160 GeV (e: p_T^miss > 50 GeV), b-veto | W(ℓν) lost lepton |
| top-μ, top-e | 1 tight lepton + ≥ 1 b tag | tt̄ / single t |
| QCD sideband | Δφ_min < 0.5 | QCD normalisation and shape |

A cutflow table per region and process (weighted MC, unblinded CR data) is a Phase-1/3 deliverable from `08_histograms/`.

---

## 5. Background estimation

### 5.1 Simultaneous SR + CR fit with transfer factors (primary)

This is the CMS monojet / mono-V method (JHEP 11 (2021) 153):

- In every SR bin *i* (U bin × category), the **Z(νν) yield μ_i is a free parameter**.
- **Linking to the CRs:**
  - Z(ℓℓ): N_i^ℓℓ = μ_i / R_i^ℓℓ
  - γ+jets: N_i^γ = μ_i / R_i^γ
  - W in the SR: μ_i × R_i^{W/Z}, constrained by the 1ℓ CRs through R_i^ℓ
- **TFs:** the R_i are MC ratios in the same hadronic selection. Their uncertainties are experimental (ID, trigger, veto efficiency) and theory: the Lindert-scheme QCD/EW/mixed nuisances, correlated across U bins as prescribed.
- **Tagger mistag:** the CRs share the s-candidate and tagger selection, so the V+jets mistag rate is measured in data. The TFs depend only weakly on tagger modelling. If the tight-WP CRs are statistics-limited, the fallback is loose-WP CRs × a MC pass/fail ratio with an uncertainty from data–MC comparison in the loose CRs.
- **tt̄:** a free normalisation per category, constrained by the top CRs. Shape uncertainties: top-p_T reweighting, ISR/FSR, h_damp.
- **QCD:** taken from the Δφ_min-inverted sideband with an ABCD-like transfer in (Δφ_min × p_T^miss), closure tested in MC. Expected to be at the percent level.
- **Dibosons and SM Higgs:** MC with cross-section and theory uncertainties.
- **Implementation:** a Combine workspace using `RooParametricHist` with `RooFormulaVar` TF links, generated in `11_fit/`.

### 5.2 Validation and blinding

| Check | What it tests |
|---|---|
| CR-only fit, predicting the SR in m_reco sidebands (outside all s windows, e.g. the W/Z/top mass region) | TF method and theory TFs |
| CR-only fit, predicting the SR in a low-D_4q region | mistag transfer |
| Pre-/post-fit data–MC in every CR, for U, m_reco, D_4q and pNN inputs | modelling |
| Z(νν)V(qq̄) peak at m_V in the split/loose region | jet mass scale/resolution and V tagging |
| Injection tests (signal injected in Asimov and toys) | fit bias and closure |

**Blinding:** SR data in the s-mass windows at tagger-pass stay blinded until the background model, systematics and expected results are frozen, and the user approves unblinding.

---

## 6. Workflow and tooling

```
NanoAOD v9/v15 ─▶ Stage-1 skim ─▶ Stage-2 ntuples ─▶ tagger/pNN ─▶ histograms (SR+CRs) ─▶ workspace ─▶ Combine
 (DAS, xrootd)    RDF C++, condor   uproot/awkward    PyTorch CPU    hist                 TF links      v10
```

- **Stage-1 skim (condor):** reads trigger bits and MET first, then keeps events with recoil > 200 GeV with ≥ 1 AK8 jet (SR/μ/μμ), or a tight e/γ (e/ee/γ CRs). Branch list is slimmed.
- **Stage-2:**
  - corrections via correctionlib/jsonPOG: JEC/JER (AK4+AK8) with p_T^miss propagation, pileup, lepton/photon SFs, b-tag SFs, ParticleNet W-tag SFs (Run 2), V+jets k-factors
  - object building and region assignment
  - parquet ntuples
- **Trigger efficiency:** the p_T^miss-NoMu trigger is measured in single-electron data and single-μ MC, with SFs vs U.
- **4-prong tagger calibration:** no official SFs exist for X→4q. The plan is CMS Lund-plane reweighting (per-prong matched reweighting of signal MC using the Lund-plane density ratio measured in tt̄/W data), plus an in-situ check on merged tops and Ws in the semileptonic tt̄ region.
- **Statistics:** Combine v10 (CMSSW_14_1_x), built by `00_setup/` inside this repo under `external/` (git-ignored).
- **Environment:** a repo-local env (`env/`, git-ignored, built by `00_setup/`) with uproot, awkward, coffea, correctionlib, hist, torch, xgboost. The user's existing envs are not modified.

**Repository layout.** The layout follows `runiii-higgs-lfv`. Each analysis step has one numbered directory `NN_xxx/` (sub-steps are `NNpM_xxx/`), and each step maps to one AN section. The AN section titles are provisional: the AN structure will be fixed later.

| Step | Content | AN section |
|---|---|---|
| `00_setup/` | repo env, Combine build, proxy and condor wrappers | software (appendix) |
| `01_samples/` | DAS sample lists, lumi (brilcalc), cross sections, UL `GenModel` scan points | Data and simulated samples |
| `02_signal/` | gen-level topology study (s boost, ΔR(V,V)); McM-cloned cards, Track B private production and its validation against UL | Signal model and simulation |
| `03_skims/` | Stage-1 RDF skimmer, condor submission and bookkeeping | Event preselection |
| `04_processing/` | Stage-2: corrections, objects, s candidates, region assignment → parquet | Object and event selection |
| `05_trigger/` | p_T^miss-trigger efficiency and SFs | Trigger |
| `06_tagging/` | D_4q / D_V, DDT maps, Lund-plane calibration, WP optimisation | s-candidate tagging |
| `07_pnn/` | parametric NN: training, inference, validation | Event classification |
| `08_histograms/` | SR/CR histograms, cutflows, data/MC plots | Signal and control regions |
| `09_background/` | TFs, V+jets theory uncertainties, QCD Δφ sideband | Background estimation |
| `10_systematics/` | systematic variations and summary tables | Systematic uncertainties |
| `11_fit/` | workspace (TF links), CR-only fits, sideband and injection tests, impacts, GoF | Statistical model and validation |
| `12_results/` | limits, relic-density and DD overlays, simplified likelihood | Results and interpretation |

**Outside the numbered steps:**
- `README.md`: this proposal.
- `STATUS.md`: the session log (done, running jobs, next, open questions).
- `docs/`: `decisions.md` and the AN source.
- `common/`: shared python and YAML configs (samples, lumi, `triggers.yaml`, `regions.yaml`).

**Step README.** Every step directory has a short `README.md` with:
1. **Purpose:** what the step does and which AN section, figures and tables it produces.
2. **Inputs → outputs:** the paths it reads and writes.
3. **Commands:** the commands to run in sequence, copy-pasteable, that reproduce that AN section's results.

Track A and Track B run through the same steps, with the era passed as an argument. Small AN-ready outputs go in `<step>/results/` (git-ignored). Large outputs go in the approved `/groups` area under the same step name.

---

## 7. Machine learning

### 7.1 Jet tagging

GloParT3 (Run 3) and ParticleNet/DeepAK8 (Run 2) are used as provided. The analysis work is in:
1. Building D_4q and D_V from class probabilities.
2. Mass decorrelation with DDT maps in (ρ = ln(m²/p_T²), p_T).
3. WP optimisation on Asimov limits per (m_s, m_Z′).
4. Calibration (Section 6).

### 7.2 Event-level parametric NN (pNN)

- **Model:** a dense/residual NN conditioned on (m_s, m_Z′) (Baldi et al., EPJC 76 (2016) 235). One model covers the whole signal grid and interpolates between generated points.
- **Inputs:**
  - U, m_reco, D_4q (or D_V₁, D_V₂ and m_JJ for S), N-subjettiness ratios
  - p_T(s)/U, Δφ(s, U), Δφ_min, H_T and N of AK4 jets away from s
- **Constraint from the TF method:** every input must be computable identically in SR and CRs, with leptons/photon removed and U in place of p_T^miss. This design rule is enforced in code.
- **Training:**
  - Signal: all grid points, each event labelled with its own mass point.
  - Background: Z(νν), W(ℓν) and tt̄ MC, with the mass parameter sampled from the signal prior.
  - 5-fold, so every MC event is evaluated by a model that never saw it. Small enough for CPU.
- **Use:** pNN bins replace the fixed m_reco window and tagger-WP categories. U stays the fitted variable.
- **Baseline:** cut-based (tagger WP + mass window). The pNN is adopted only if it improves the expected limit by ≥ 15% without degrading CR-to-SR closure.

---

## 8. Statistical interpretation

**Likelihood:** a binned fit of U in SR + 7 CRs × (M, S) × (tagger / pNN categories) × era, with:
- free Z(νν) per SR bin, linked to the CRs through the TFs
- free tt̄ normalisations
- signal strength μ per (m_s, m_Z′, m_χ) hypothesis

**Systematic uncertainties (planned):**

| Source | Treatment |
|---|---|
| Luminosity (per year, correlated parts) | lnN |
| Pileup | shape |
| JES (split sources), JER (AK4 + AK8), unclustered p_T^miss | shape |
| Jet mass scale / resolution | shape, from the W peak in semileptonic tt̄ |
| 4-prong tagger SF (Lund-plane reweighting stat, syst, prong matching) | shape on signal |
| V-tag SFs (split category), b-tag SFs | shape / lnN |
| e, μ, γ ID / iso / reco; τ_h veto | lnN (affects TFs) |
| p_T^miss-trigger SFs, lepton/photon trigger SFs | shape |
| V+jets theory on TFs: QCD scales, EW (incl. Sudakov), mixed QCD×EW, PDF, γ/Z ratio | correlated shape nuisances (Lindert scheme) |
| tt̄ shape (top p_T, ISR/FSR, h_damp); normalisation free | shape |
| Diboson / SM Higgs cross sections | lnN |
| QCD normalisation (Δφ transfer closure) | lnN |
| L1 prefiring (2016–17), HEM (2018) | shape |
| Signal: μ_R/μ_F, PDF, PS; interpolation uncertainty | shape / lnN |
| MC statistics | `autoMCStats` |

**Results:**
1. **Blinded:** Asimov expected limits, CR-only and background-only fits, impacts, GoF (saturated), signal-injection closure.
2. **Unblinded** (after approval), first Track A, then Track B, then combined:
   - 95% CL upper limits on σ/σ_theory (asymptotic CL_s; toys where U bins are low-count) in the (m_Z′, m_s) plane at m_χ = 200 GeV, and in (m_Z′, m_χ) at fixed m_s
   - WW and ZZ shown together (SM-like branching ratios) and separately
   - direct comparison with ATLAS 0ℓ/1ℓ and CMS EXO-21-012
3. **Dark-matter context:**
   - relic-density contour (Ωh² = 0.12, computed with MadDM on the same UFO) overlaid on the exclusion
   - spin-dependent direct-detection comparison
4. **Reuse:** a public-style simplified likelihood (SR/CR yields + covariance) and visible-cross-section limits per U bin.

Tools: `combine -M AsymptoticLimits | FitDiagnostics | GoodnessOfFit | MultiDimFit`, `combineTool.py -M Impacts`, `-M HybridNew` for the toy-based checks.

---

## 9. Plan of work (phases)

| Phase | Content | Steps | Done when | ≈ sessions |
|---|---|---|---|---|
| 0. Setup | Repo env, Combine build; `samples_{run2,run3}.yaml` from DAS; lumi; parse UL signal `GenModel` points; McM card extraction; gen-level study of s boost and ΔR(V,V) vs (m_Z′, m_s) to fix the M/S design | 00, 01, 02 | env builds; sample lists complete; gen-level topology map | 1–2 |
| 1. Track A skims | RDF skimmer, condor over UL MET/SingleMuon/SingleElectron/EGamma/SinglePhoton + MC; first cutflows | 03, 08 | skims on disk with bookkeeping | 2–3 |
| 2. Track B signal | Private 13.6 TeV production (validated against one UL point first) | 02 | grid in NanoAODv15, validated | 2–3 (runs in background) |
| 3. Objects & CRs (Run 2) | Corrections, trigger SFs, V+jets k-factors, CR data/MC, jet-mass validation | 04, 05, 08 | CRs agree within uncertainties | 2–3 |
| 4. Tagging & pNN | Tagger choice, DDT, Lund-plane calibration, pNN vs cut-based | 06, 07 | Asimov limit table; closure checks pass | 2–3 |
| 5. Workspace & validation | TF workspace, CR-only fits, sideband predictions, injection tests | 09, 11 | validation plots signed off | 2 |
| 6. Run 2 blinded results | Full systematics, expected limits, impacts, GoF | 10, 11, 12 | frozen for unblinding | 1–2 |
| 7. Track B (2024–2025) | Re-run chain with GloParT3 and Run 3 corrections | 03–12 | Run 3 blinded results | 3–4 |
| 8. Unblinding & interpretation | Run 2 → Run 3 → combination (each with approval); relic and DD overlays | 12 | final limits and AN results section | 1–2 |
| 9. Extensions | Lepton-in-jet ℓνqq category; 2022–23 (v12); m_s > 2m_t (s → tt̄) | as needed | as justified by gain | open |

Phases 1 and 2 run in parallel on condor. The Track A pipeline is the template for Track B.

---

## 10. How the sessions will go

This is a multi-session project run from glados (`glados.crc.nd.edu`) through Claude Code, with the user logged in. Claude makes the analysis decisions. The user keeps control of anything irreversible or costly.

**Session 1 (this one):** select the topic, verify the literature and the CMS gap, check samples, triggers and taggers in DAS/NanoAOD, write this README. Nothing else.

**Every later session:**
1. **Orient.** Read `README.md`, `STATUS.md` and `git log`; check `condor_q` for running jobs; report a three-line "where we are / what's next".
2. **Work in small, verifiable steps.**
   - Each step ends with a check: a cutflow, a plot, a closure test.
   - Long jobs go to condor and are monitored while other work proceeds.
   - Nothing heavy runs on the login node: the session has 1 core, and there is no GPU.
3. **Record.**
   - `STATUS.md` gets: done, running (cluster IDs, output paths), next, open questions.
   - Non-obvious choices go to `docs/decisions.md` with the reason.
   - The step's `README.md` command list is updated in the same commit as any change to how its results are made.
4. **Commit.** A local git commit at the end of each session with the user's OK. Nothing is pushed unless asked.

**User checkpoints (Claude stops and asks):**

| When | Why |
|---|---|
| Grid proxy expired | `voms-proxy-init` needs the user's passphrase |
| Before large condor submissions (> ~500 jobs) or private signal production | shared resources |
| Before writing outside this repo | Large outputs need a dedicated area, proposed as `/groups/cjessop/users/jkil/darkhiggs/` (~4 TB free on `/groups`; ~42 GB free in `/users`). Created only after approval. |
| Unblinding (Track A, Track B, combination) | analysis integrity |
| Any physics-scope change | e.g. adding the ℓνqq category or 2022–23 data |

**Ground rules:**
- Only this repo, and the approved data area, are modified. Pre-existing repos (`run3-vbsvvh`, `VBSVVH`, `hbb-run3_old`, `runiii-higgs-lfv`, `run3-vbfhgamma`) and existing conda envs are read-only.
- No unblinded SR data in signal windows before approval.
- Every AN number, table and figure is reproducible by running the commands in its step's `README.md`.

**Known glados facts used in planning:**
- The login shell sets up `CMSSW_16_1_0_pre2`, whose `python3` lacks `fsspec-xrootd`. The repo env will be used explicitly.
- DAS and xrootd (`cmsxrootd.fnal.gov`) reads work.
- ND condor:
  - slots advertise `HasSingularity` and accept `SingularityImage`
  - the memory request is a hard limit (≥ 8 GB when compiling)
  - jobs need `X509_CERT_DIR`/`X509_VOMS_DIR` from `/cvmfs/grid.cern.ch`

---

## 11. Risks and mitigations

| Risk | Mitigation |
|---|---|
| No official SFs for 4-prong tagging | Lund-plane reweighting + merged-top/W in-situ checks; the split category uses V tagging, which has official SFs |
| Run 2 NanoAOD lacks GloParT | ParticleNet / DeepAK8-MD H4q and τ₄/τ₂-DDT; custom GloParT3 inference on UL MiniAOD only if Asimov gain justifies the cost |
| Private Run 3 signal production cost | Coarse grid + pNN/acceptance interpolation; 2024 first; validate chain on one UL point |
| Low CR statistics at tight tagger WPs | Loose-WP CRs × MC pass/fail ratio with data-driven uncertainty |
| V+jets TF theory at 13.6 TeV | NLO FXFX V+jets samples + EW corrections; cross-check against Run 2 scheme |
| Lepton-in-jet signal leaking into the 0ℓ SR | Fine: it is signal; orthogonality with the ℓνqq extension via GloParT3 argmax class |
| Large data volume | Two-pass skims (trigger/MET bits first); per-job bookkeeping and resubmission |
| s → tt̄ dilutes WW/ZZ for m_s > 2m_t | Report limits including all s decays; top-like 4-prong jets partly accepted; dedicated s → tt̄ as an extension |

---

## 12. Key references

- M. Duerr, F. Kahlhoefer, K. Schmidt-Hoberg, T. Schwetz, S. Vogl, *How to save the WIMP: global analysis of a dark matter model with two s-channel mediators*, JHEP 09 (2016) 042, arXiv:1606.07609.
- M. Duerr, A. Grohsjean, F. Kahlhoefer, B. Penning, K. Schmidt-Hoberg, C. Schwanenberger, *Hunting the dark Higgs*, JHEP 04 (2017) 143, arXiv:1701.08780.
- ATLAS, *Dark Higgs → W⁺W⁻ or ZZ in fully hadronic final states*, PRL 126 (2021) 121802, arXiv:2010.06548.
- ATLAS, *Dark Higgs → W⁺W⁻ in the one-lepton final state*, JHEP 07 (2023) 116, arXiv:2211.07175.
- CMS, *Dark matter in W⁺W⁻ events with transverse momentum imbalance*, JHEP 03 (2024) 134, arXiv:2310.12229.
- CMS, *Dark matter with a Higgs boson decaying to bottom quarks*, PRD 113 (2026) 092016, arXiv:2601.11330.
- CMS, *Energetic jets and large missing transverse momentum (monojet / mono-V)*, JHEP 11 (2021) 153, arXiv:2107.13021.
- J. M. Lindert et al., *Precise predictions for V+jets dark matter backgrounds*, EPJC 77 (2017) 829, arXiv:1705.04664.
- P. Baldi et al., *Parameterized neural networks for high-energy physics*, EPJC 76 (2016) 235, arXiv:1601.07913.
- H. Qu, C. Li, S. Qian, *Particle Transformer for jet tagging*, arXiv:2202.03772 (architecture underlying GloParT).
- CMS, *Combine*, Comput. Softw. Big Sci. 8 (2024) 19, arXiv:2404.06614.
