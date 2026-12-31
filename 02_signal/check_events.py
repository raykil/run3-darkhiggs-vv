"""Completeness of private NANO: per-file and per-dataset NANO Events entries vs MiniAOD nevents from DAS.
Usage: check_events.py <outdir>/<name>.jobs [...] (needs dasgoclient and a grid proxy)"""
import collections, subprocess, sys, uproot

jobs = [l.split() for f in sys.argv[1:] for l in open(f) if l.strip()]

def das_dataset(lfn):
    p = lfn.split('/')
    return f"/{p[4]}/{p[3]}-{p[6]}/{p[5]}"

def nano_entries(path):
    try:
        return uproot.open(path)['Events'].num_entries
    except Exception as err:
        print('BAD', path, err)
        return 0

mini, das_total = {}, collections.Counter()
for ds in sorted({das_dataset(j[2]) for j in jobs}):
    out = subprocess.run(['dasgoclient', f'-query=file dataset={ds} | grep file.name, file.nevents'], capture_output=True, text=True, check=True).stdout
    for name, nev in (l.split() for l in out.splitlines() if l.strip()):
        mini[name] = int(nev)
        das_total[ds] += int(nev)

nano, files_bad = collections.Counter(), collections.defaultdict(list)
for era, fast, lfn, out in jobs:
    dataset = das_dataset(lfn)
    n = nano_entries(out)
    nano[dataset] += n
    if n != mini[lfn]:
        files_bad[dataset].append(f"{era} {out.split('/')[-1]}: NANO {n} vs MiniAOD {mini[lfn]}")

for dataset in sorted(das_total):
    status = 'OK ' if nano[dataset] == das_total[dataset] and not files_bad[dataset] else 'BAD'
    print(status, dataset, nano[dataset], das_total[dataset], *files_bad[dataset], sep='  ')
ok = sum(nano[p] == das_total[p] and not files_bad[p] for p in das_total)
print(f"{ok}/{len(das_total)} datasets match; {sum(nano.values())} NANO events, {len(jobs)} files")
