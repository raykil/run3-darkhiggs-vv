"""Mass points of the UL FastSim scans from the per-event GenModel_* flags: events and sum of genWeight per sample, era and point.
Usage: scan_points.py <outdir>/scans.jobs → common/scan_points_run2.csv"""
import collections, csv, pathlib, re, sys
from concurrent.futures import ThreadPoolExecutor
import uproot

POINT = re.compile(r"GenModel_DarkHiggsTo(?:WW|ZZ)_mZp(\d+)_mhs(\d+)_mChi(\d+)")

def count(job):
    era, _, lfn, path = job
    events = uproot.open(path)["Events"]
    names = [k for k in events.keys() if k.startswith("GenModel_")]
    arrays = events.arrays(names + ["genWeight"], library="np")
    assert (sum(arrays[n].astype(int) for n in names) == 1).all(), f"{path}: event without exactly one GenModel flag"
    sample = lfn.split("/")[4].split("_TuneCP5")[0]
    return [((sample, era, *map(int, POINT.fullmatch(n).groups())), arrays[n].sum(), arrays["genWeight"][arrays[n]].sum()) for n in names]

jobs = [line.split() for line in open(sys.argv[1]) if line.strip()]
totals = collections.defaultdict(lambda: [0, 0.0])
with ThreadPoolExecutor(8) as pool:
    for key, nevents, sumw in (entry for result in pool.map(count, jobs) for entry in result):
        totals[key][0] += int(nevents)
        totals[key][1] += float(sumw)

with open(pathlib.Path(__file__).parents[1] / "common/scan_points_run2.csv", "w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["sample", "era", "mZp", "mhs", "mChi", "nevents", "sumw"])
    writer.writerows([*key, n, f"{w:.6g}"] for key, (n, w) in sorted(totals.items()))
print(f"{len(totals)} (sample, era, point) rows, {sum(n for n, _ in totals.values())} events from {len(jobs)} files")
