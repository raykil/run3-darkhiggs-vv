"""Completeness of the skims: events read by the jobs of each dataset (first cutflow bin) vs the DAS event count.
Usage: check_skims.py <outdir>"""
import sys
from pathlib import Path

import uproot
import yaml

samples = yaml.safe_load(open(Path(__file__).resolve().parents[1] / "common/samples_run2.yaml"))
expected_events = {tuple(dataset.split("/")[1:3]): info["nevents"]
                   for groups in samples.values() for datasets in groups.values() for dataset, info in datasets.items()}

n_complete, skim_dirs = 0, sorted(path for path in Path(sys.argv[1]).glob("*/*") if path.is_dir())
for skim_dir in skim_dirs:
    skims = sorted(skim_dir.glob("skim_*.root"))
    cutflows = [uproot.open(skim)["cutflow"].values() for skim in skims]
    n_read = sum(cutflow[0] for cutflow in cutflows)
    n_kept = sum(cutflow[-1] for cutflow in cutflows)
    expected = expected_events[skim_dir.parent.name, skim_dir.name]
    is_complete = n_read == expected
    n_complete += is_complete
    size_gb = sum(skim.stat().st_size for skim in skims) / 1e9
    print("OK " if is_complete else "BAD", f"/{skim_dir.parent.name}/{skim_dir.name}",
          f"{n_read:.0f}/{expected} events read, {n_kept / max(n_read, 1):.2%} kept, {size_gb:.1f} GB", sep="  ")
print(f"{n_complete}/{len(skim_dirs)} datasets complete")
