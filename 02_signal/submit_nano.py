"""Write the condor task for private UL NanoAODv15 signal: one job per MiniAODv2 file (UL16APV fixed points are central).
Usage: submit_nano.py <outdir> <name> [--match REGEX] [--max-jobs N]; then condor_submit <outdir>/<name>.sub"""
import argparse
import os
import re
import subprocess
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('outdir', type=Path)
parser.add_argument('name', help='task name for <name>.jobs / <name>.sub')
parser.add_argument('--match', default='', help='regex on dataset name, e.g. _mZp for fixed points only')
parser.add_argument('--max-jobs', type=int, default=0, help='max jobs in the queue at once (4 cores each); 0 = no cap')
args = parser.parse_args()

signal = yaml.safe_load(open(REPO / 'common/samples_run2.yaml'))['signal']
datasets = [d for g, ds in signal.items() if g.endswith('_mini') for d in ds if 'APV' not in d and re.search(args.match, d)]

jobs = []
for ds in datasets:
    era = re.search(r'RunIISummer20(UL1[678])', ds).group(1)
    outdir = args.outdir / ds.split('/')[1] / era
    outdir.mkdir(parents=True, exist_ok=True)
    lfns = subprocess.run(['dasgoclient', f'-query=file dataset={ds}'], capture_output=True, text=True, check=True).stdout.split()
    jobs += [f'{era} {int("FSMiniUL" in ds)} {lfn} {outdir / Path(lfn).name}' for lfn in lfns]

(args.outdir / 'logs').mkdir(exist_ok=True)
jobs_file = args.outdir / f'{args.name}.jobs'
jobs_file.write_text('\n'.join(jobs) + '\n')
(args.outdir / f'{args.name}.sub').write_text(f'''universe = vanilla
{f"max_materialize = {args.max_jobs}" if args.max_jobs else ""}
executable = {REPO}/02_signal/nano_job.sh
arguments = $(era) $(fast) $(lfn) out.root
environment = "NTHREADS=4"
request_cpus = 4
request_memory = 8000
requirements = (HasSingularity =?= True)
MY.SingularityImage = "/cvmfs/unpacked.cern.ch/registry.hub.docker.com/cmssw/el8:x86_64"
x509userproxy = /tmp/x509up_u{os.getuid()}
use_x509userproxy = True
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
transfer_output_files = out.root
transfer_output_remaps = "out.root = $(out)"
log = {args.outdir}/logs/$(Cluster).log
output = {args.outdir}/logs/$(Cluster).$(Process).out
error = {args.outdir}/logs/$(Cluster).$(Process).err
+JobBatchName = "darkhiggs_nano_{args.name}"
+project_Name = "cmssurfandturf"
queue era,fast,lfn,out from {jobs_file}
''')
print(f'{len(datasets)} datasets, {len(jobs)} jobs -> condor_submit {args.outdir}/{args.name}.sub')
