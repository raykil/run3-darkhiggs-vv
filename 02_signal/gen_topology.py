"""Gen-level s → VV → 4q topology per scan point, for events with p_T(χχ) > 250 GeV:
merged (all 4 quarks within one AK8, or AK15, cone around s) or split (each V's quarks within an AK8 cone around that V, V's apart),
plus the median s p_T and ΔR(V,V).
Usage: gen_topology.py <outdir>/scans.jobs <files per scan> → 02_signal/results/gen_topology.{csv,png}"""
import re
import sys
from pathlib import Path

import awkward as ak
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import uproot
import vector

vector.register_awkward()

AK8_RADIUS = 0.8
AK15_RADIUS = 1.5  # wide-jet alternative for the merged topology at moderate s boost
MET_CUT = 250  # GeV: signal-region p_T^miss cut, on the trigger plateau
DARK_HIGGS, DARK_MATTER = 54, 52
POINT = re.compile(r"GenModel_DarkHiggsTo(WW|ZZ)_mZp(\d+)_mhs(\d+)_mChi(\d+)")
GEN_BRANCHES = ["GenPart_pdgId", "GenPart_genPartIdxMother", "GenPart_pt", "GenPart_eta", "GenPart_phi", "GenPart_mass"]
POINT_COLUMNS = ["decay", "mZp", "mhs", "mChi"]


def first_copy(index, pdg_id, mother):
    """Index of the first copy of each particle: Pythia records a particle again after each recoil."""
    for _ in range(10):
        parent = mother[index]
        parent_or_self = ak.where(parent >= 0, parent, index)
        index = ak.where(pdg_id[parent_or_self] == pdg_id[index], parent_or_self, index)
    return index


def event_points(arrays, flag_names: list[str]) -> pd.DataFrame:
    flags = np.stack([ak.to_numpy(arrays[name]) for name in flag_names], axis=1)
    point_table = [POINT.fullmatch(name).groups() for name in flag_names]
    points = pd.DataFrame(point_table, columns=POINT_COLUMNS).astype({"mZp": int, "mhs": int, "mChi": int})
    return points.iloc[flags.argmax(axis=1)].reset_index(drop=True)


def topology(arrays) -> pd.DataFrame:
    pdg_id = arrays.GenPart_pdgId
    mother = arrays.GenPart_genPartIdxMother
    particles = ak.zip({"pt": arrays.GenPart_pt, "eta": arrays.GenPart_eta, "phi": arrays.GenPart_phi,
                        "mass": arrays.GenPart_mass}, with_name="Momentum4D")
    mother_pdg_id = ak.where(mother >= 0, pdg_id[ak.where(mother >= 0, mother, 0)], 0)
    is_boson = (abs(pdg_id) == 24) | (pdg_id == 23)
    mother_is_boson = (abs(mother_pdg_id) == 24) | (mother_pdg_id == 23)
    particle_index = ak.local_index(pdg_id)

    boson_index = particle_index[is_boson & (mother_pdg_id == DARK_HIGGS)]
    quark_index = particle_index[(abs(pdg_id) <= 5) & mother_is_boson]
    chi_index = particle_index[abs(pdg_id) == DARK_MATTER]
    is_four_quark = (ak.num(boson_index) == 2) & (ak.num(quark_index) == 4) & (ak.num(chi_index) == 2)

    quark_boson_index = first_copy(mother[quark_index], pdg_id, mother)
    four_quark_particles = particles[is_four_quark]
    chis = four_quark_particles[chi_index[is_four_quark]]
    met = (chis[:, 0] + chis[:, 1]).pt
    bosons = four_quark_particles[boson_index[is_four_quark]]
    dark_higgs = bosons[:, 0] + bosons[:, 1]
    quarks = four_quark_particles[quark_index[is_four_quark]]
    quark_bosons = four_quark_particles[quark_boson_index[is_four_quark]]

    dr_bosons = bosons[:, 0].deltaR(bosons[:, 1])
    quark_distance_to_s = quarks.deltaR(dark_higgs)
    quarks_in_ak8 = ak.sum(quark_distance_to_s < AK8_RADIUS, axis=1)
    merged = quarks_in_ak8 == 4
    merged_3q = quarks_in_ak8 >= 3  # GloParT3 XWW3q class: one quark outside the jet
    merged_ak15 = ak.all(quark_distance_to_s < AK15_RADIUS, axis=1)
    bosons_contained = ak.all(quarks.deltaR(quark_bosons) < AK8_RADIUS, axis=1)
    split = ~merged & bosons_contained & (dr_bosons > AK8_RADIUS)

    columns = {"met": met, "merged": merged, "merged_3q": merged_3q, "merged_ak15": merged_ak15, "split": split, "pt_s": dark_higgs.pt, "dr_vv": dr_bosons}
    selected = pd.DataFrame({name: ak.to_numpy(values) for name, values in columns.items()})
    selected.index = np.flatnonzero(ak.to_numpy(is_four_quark))
    return selected[selected.met > MET_CUT]


def process(path: str) -> pd.DataFrame:
    tree = uproot.open(path)["Events"]
    flag_names = [key for key in tree.keys() if key.startswith("GenModel_")]
    arrays = tree.arrays(flag_names + GEN_BRANCHES)
    events = event_points(arrays, flag_names)
    return events.join(topology(arrays)).assign(selected=lambda frame: frame.met.notna())


def summarize(events: pd.DataFrame) -> pd.DataFrame:
    per_point = events.groupby(POINT_COLUMNS)
    selected_events = events[events.selected].astype({"merged": bool, "merged_3q": bool, "merged_ak15": bool, "split": bool})
    selected = selected_events.groupby(POINT_COLUMNS)
    return pd.DataFrame({
        "n_events": per_point.size(),
        "acceptance": per_point.selected.mean(),
        "frac_merged": selected.merged.mean(),
        "frac_merged_3q": selected.merged_3q.mean(),
        "frac_split": selected.split.mean(),
        "frac_merged_ak15": selected.merged_ak15.mean(),
        "pt_s_median": selected.pt_s.median().round(1),
        "dr_vv_median": selected.dr_vv.median().round(3),
    }).reset_index()


def plot(summary: pd.DataFrame, path: Path, m_chi: int = 200):
    figure, axes = plt.subplots(2, 4, figsize=(22, 9), layout="constrained")
    for row, decay in enumerate(["WW", "ZZ"]):
        for column, fraction in enumerate(["frac_merged", "frac_merged_3q", "frac_split", "frac_merged_ak15"]):
            benchmark_points = summary[(summary.decay == decay) & (summary.mChi == m_chi)]
            grid = benchmark_points.pivot(index="mhs", columns="mZp", values=fraction)
            image = axes[row, column].imshow(grid, origin="lower", aspect="auto", vmin=0, vmax=1, cmap="viridis")
            axes[row, column].set_xticks(range(len(grid.columns)), grid.columns, rotation=90)
            axes[row, column].set_yticks(range(len(grid.index)), grid.index)
            axes[row, column].set_title(f"s → {decay}: {fraction.removeprefix('frac_')} (m_χ = {m_chi} GeV)")
    figure.supxlabel("m_Z′ (GeV)")
    figure.supylabel("m_s (GeV)")
    figure.colorbar(image, ax=axes, label=f"fraction of 4q events with p_T(χχ) > {MET_CUT} GeV")
    figure.savefig(path, dpi=120)


jobs_file, files_per_scan = sys.argv[1], int(sys.argv[2])
result_dir = Path(__file__).resolve().parent / "results"
ul17_jobs = [line.split() for line in open(jobs_file) if line.startswith("UL17")]
scan_of_file = pd.Series({job[3]: job[2].split("/")[4] for job in ul17_jobs})
scan_of_file = scan_of_file[~scan_of_file.str.contains("_ms500_")]  # copies of ms400 (same m_s = 400 points)
paths = scan_of_file.groupby(scan_of_file).head(files_per_scan).index
events = pd.concat([process(path) for path in paths], ignore_index=True)
summary = summarize(events)
result_dir.mkdir(parents=True, exist_ok=True)
summary.to_csv(result_dir / "gen_topology.csv", index=False)
plot(summary, result_dir / "gen_topology.png")
print(f"{len(paths)} files, {len(events)} events, {len(summary)} points")
