"""Stage-1 skim of NanoAODv15 files: golden JSON, MET filters, trigger OR, recoil in any channel, AK8 candidate jets; branches.txt kept.
Usage: skim.py <era> <primary dataset | mc | fastsim> <text file with input LFNs or paths> <output.root>  (needs ROOT, see README)"""
import json
import re
import subprocess
import sys
from pathlib import Path

import ROOT
import yaml

COMMON = Path(__file__).resolve().parents[1] / "common"
REDIRECTORS = ["root://cmsxrootd.fnal.gov/", "root://cms-xrd-global.cern.ch/", "root://xrootd-cms.infn.it/"]
TRIGGER_GROUPS = {
    "MET": ["met"],
    "SingleMuon": ["muon"],
    "SingleElectron": ["electron"],
    "SinglePhoton": ["photon"],
    "EGamma": ["electron", "photon"],
    "mc": ["met", "muon", "electron", "photon"],
    "fastsim": [],  # no trigger simulation in FastSim
}
MET_FILTERS = [
    "Flag_goodVertices",
    "Flag_globalSuperTightHalo2016Filter",
    "Flag_HBHENoiseFilter",
    "Flag_HBHENoiseIsoFilter",
    "Flag_EcalDeadCellTriggerPrimitiveFilter",
    "Flag_BadPFMuonFilter",
    "Flag_BadPFMuonDzFilter",
    "Flag_eeBadScFilter",
]
GEN_MODEL = re.compile(r"GenModel_DarkHiggsTo(?:WW|ZZ)_mZp(\d+)_mhs(\d+)_mChi(\d+)")

era, sample_type, input_list, output = sys.argv[1:]
is_data = sample_type not in ("mc", "fastsim")
kept_branches = re.compile("|".join(Path(__file__).with_name("branches.txt").read_text().split()))
paths_by_group = yaml.safe_load(open(COMMON / "triggers.yaml"))[era]
era_paths = sorted({path for paths in paths_by_group.values() for path in paths})
met_filters = MET_FILTERS + (["Flag_ecalBadCalibFilter"] if era in ("UL17", "UL18") else [])
required_paths = [path for group in TRIGGER_GROUPS[sample_type] for path in paths_by_group[group]]

ROOT.gInterpreter.Declare("""
std::map<unsigned, std::vector<std::pair<unsigned, unsigned>>> golden_lumis;

bool is_golden(unsigned run, unsigned lumi) {
  for (const auto& [first, last] : golden_lumis[run])
    if (first <= lumi && lumi <= last) return true;
  return false;
}
""")
# separate Declare: ROOT 6.36 fails to compile the global map and this function together
ROOT.gInterpreter.Declare("""
float recoil(float met_pt, float met_phi, const ROOT::RVecF& pt, const ROOT::RVecF& phi) {
  return std::hypot(met_pt * std::cos(met_phi) + ROOT::VecOps::Sum(pt * cos(phi)),
                    met_pt * std::sin(met_phi) + ROOT::VecOps::Sum(pt * sin(phi)));
}
""")
if is_data:
    golden_json = yaml.safe_load(open(COMMON / "lumi_run2.yaml"))[era]["golden_json"]
    for run, lumi_ranges in json.load(open(golden_json)).items():
        for first, last in lumi_ranges:
            ROOT.golden_lumis[int(run)].push_back(ROOT.std.pair("unsigned", "unsigned")(first, last))


def skim(url: str, partial_output: str) -> None:
    input_file = ROOT.TFile.Open(url)
    events = input_file.Get("Events")
    df = ROOT.RDataFrame(events)
    branches = [str(name) for name in df.GetColumnNames()]

    for path in set(era_paths) - set(branches):
        df = df.Define(path, "false")
    model_flags = {flag: match.groups() for flag in branches if (match := GEN_MODEL.fullmatch(flag))}
    mass_names = ("mZp", "mhs", "mChi") if model_flags else ()
    for i, mass_name in enumerate(mass_names):
        df = df.Define(mass_name, " + ".join(f"{masses[i]} * {flag}" for flag, masses in model_flags.items()))

    df = df.Define("skim_weight", "1.f" if is_data else "genWeight")
    selections = {
        "golden JSON"     : "is_golden(run, luminosityBlock)" if is_data else "true",
        "MET filters"     : " && ".join(met_filters),
        "trigger"         : " || ".join(required_paths) or "true",
        # looser than the analysis (recoil > 250, merged jet > 250, split jets > 200 GeV): room for JEC updates and JES shifts
        "recoil > 230 GeV": "max({PuppiMET_pt, recoil_muon, recoil_electron, recoil_photon}) > 230",
        "AK8 candidate"   : "Any(is_candidate_jet && FatJet_pt > 230) || Sum(is_candidate_jet) >= 2",
    }
    # veto-level leptons, a superset of the CR leptons; photon threshold below the 230 GeV of the γ CR
    recoil_objects = {
        "Muon"    : "Muon_pt > 10 && abs(Muon_eta) < 2.4 && Muon_looseId && Muon_pfIsoId >= 2",
        "Electron": "Electron_pt > 10 && Electron_cutBased >= 1",
        "Photon"  : "Photon_pt > 200 && Photon_cutBased >= 1",
    }
    for collection, requirement in recoil_objects.items():
        selected = f"selected_{collection}"
        df = df.Define(selected, requirement)
        df = df.Define(f"recoil_{collection.lower()}",
                       f"recoil(PuppiMET_pt, PuppiMET_phi, {collection}_pt[{selected}], {collection}_phi[{selected}])")

    # massive in any of the masses the analysis may use; 40 GeV is well below the W window
    df = df.Define("raw_mass", "FatJet_mass * (1 - FatJet_rawFactor)")
    df = df.Define("is_massive_jet", "FatJet_msoftdrop > 40 || raw_mass * FatJet_globalParT3_massCorrX2p > 40"
                                     " || raw_mass * FatJet_globalParT3_massCorrGeneric > 40")
    df = df.Define("is_candidate_jet", "is_massive_jet && FatJet_pt > 180 && abs(FatJet_eta) < 2.5")

    counts, weight_sums = [df.Count()], [df.Sum("skim_weight")]
    for name, requirement in selections.items():
        df = df.Filter(requirement, name)
        counts.append(df.Count())
        weight_sums.append(df.Sum("skim_weight"))

    options = ROOT.RDF.RSnapshotOptions()
    options.fLazy = True
    options.fCompressionAlgorithm = ROOT.RCompressionSetting.EAlgorithm.kZSTD
    options.fCompressionLevel = 5
    # PF candidates (≈ 1/4 of the event size) are only needed for the Lund-plane reweighting of the signal
    kept = [name for name in branches if kept_branches.fullmatch(name) and (model_flags or "PFCand" not in name)]
    columns = kept + era_paths + list(mass_names)
    snapshot = df.Snapshot("Events", partial_output, columns, options)
    snapshot.GetValue()
    if counts[0].GetValue() != events.GetEntries():
        raise RuntimeError(f"read {counts[0].GetValue()} of {events.GetEntries()} events")

    if sample_type == "mc" and not model_flags:
        # sums over all generated events, to normalise the LHE scale and PDF variations
        options.fMode, options.fLazy = "UPDATE", False
        ROOT.RDataFrame(input_file.Get("Runs")).Snapshot("Runs", partial_output, "", options)

    with ROOT.TFile.Open(partial_output, "UPDATE") as output_file:
        for histogram_name, values in (("cutflow", counts), ("cutflow_weighted", weight_sums)):
            histogram = ROOT.TH1D(histogram_name, "", len(values), 0, len(values))
            for i, (label, value) in enumerate(zip(["all", *selections], values), start=1):
                histogram.GetXaxis().SetBinLabel(i, label)
                histogram.SetBinContent(i, value.GetValue())
            output_file.WriteObject(histogram, histogram_name)


partial_outputs = []
for i, file_name in enumerate(Path(input_list).read_text().split()):
    urls = [redirector + file_name for redirector in REDIRECTORS] if file_name.startswith("/store/") else [file_name]
    partial_outputs.append(f"{output}.part{i}.root")
    for url in urls:
        try:
            skim(url, partial_outputs[-1])
            break
        except Exception as error:
            print(f"{url}: {error}", file=sys.stderr)
    else:
        sys.exit(f"no redirector could serve {file_name}")

subprocess.run(["hadd", "-fk", output, *partial_outputs], check=True)
for partial_output in partial_outputs:
    Path(partial_output).unlink()
