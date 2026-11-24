"""Closure of nano_job.sh: compare a private NanoAOD file with central NanoAOD files of the same MiniAOD, event by event.
Usage: compare_nano.py <private.root> <central.root> [central2.root ...]"""
import sys

import awkward as ak
import numpy as np
import uproot

priv = uproot.open(sys.argv[1])['Events']
events = priv['event'].array(library='np')
for path in sys.argv[2:]:
    cent = uproot.open(path)['Events']
    idx = np.flatnonzero(np.isin(cent['event'].array(library='np'), events))
    if len(idx):
        break

common = sorted(set(priv.keys()) & set(cent.keys()))
p = priv.arrays(common)
c = cent.arrays(common, entry_start=idx.min(), entry_stop=idx.max() + 1)
c = c[np.isin(c.event, events)]
p, c = p[ak.argsort(p.event)], c[ak.argsort(c.event)]
print(f'{len(c)}/{len(p)} events matched; {len(common)} common branches; '
      f'private-only: {sorted(set(priv.keys()) - set(cent.keys()))}; central-only: {sorted(set(cent.keys()) - set(priv.keys()))}')

ndiff = 0
for b in common:
    x, y = p[b], c[b]
    if x.ndim > 1 and ak.any(ak.num(x) != ak.num(y)):
        print(f'  {b}: multiplicity differs in {ak.sum(ak.num(x) != ak.num(y))} events')
        ndiff += 1
        continue
    bad = ~((x == y) | ((x != x) & (y != y)))  # NaN == NaN
    if ak.any(bad):
        reldiff = ak.max(abs(x - y) / (abs(y) + 1e-12)) if 'float' in str(ak.type(x)) else '-'
        print(f'  {b}: {ak.sum(bad)}/{ak.count(bad)} values differ, max rel. diff {reldiff}')
        ndiff += 1
print(f'{len(common) - ndiff}/{len(common)} branches identical')
