"""Write the condor task for the Stage-1 skims: each job reads whole files of one dataset, up to --gb-per-job.
Usage: submit_skims.py <outdir> <name> [--match REGEX] [--gb-per-job GB] [--max-jobs N]; then condor_submit <outdir>/<name>.sub"""
import argparse
import os
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
PRIVATE_NANO = Path("/groups/cjessop/users/jkil/darkhiggs/nano_ul")
parser = argparse.ArgumentParser()
parser.add_argument("outdir", type=Path)
parser.add_argument("name", help="task name for <name>.jobs / <name>.sub")
parser.add_argument("--match", default="", help="regex on the dataset name, e.g. ^/MET/")
parser.add_argument("--gb-per-job", type=float, default=5)
parser.add_argument("--max-jobs", type=int, default=0, help="max jobs in the queue at once; 0 = no cap")
args = parser.parse_args()


def era_of(dataset: str) -> str:
    year = re.search(r"Run20(1[678])|UL(1[678])", dataset)
    is_preVFP = "HIPM" in dataset or "APV" in dataset
    return f"UL{year.group(1) or year.group(2)}" + ("APV" if is_preVFP else "")


def das_files(dataset: str) -> list[tuple[str, int]]:
    query = f"-query=file dataset={dataset} | grep file.name, file.size"
    for attempt in range(5):
        result = subprocess.run(["dasgoclient", query], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            # DAS returns files in random order; sorted, so that a job index always means the same files
            return sorted((name, int(size)) for name, size in map(str.split, result.stdout.splitlines()))
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"DAS query failed for {dataset}: {result.stderr}")


def input_files(dataset: str) -> list[tuple[str, int]]:
    if not dataset.endswith("/MINIAODSIM"):
        return das_files(dataset)
    # signal without central NanoAODv15: private NANO made from this MiniAOD (D1)
    nano_dir = PRIVATE_NANO / dataset.split("/")[1] / era_of(dataset)
    return [(str(path), path.stat().st_size) for path in sorted(nano_dir.glob("*.root"))]


def split_by_size(files: list[tuple[str, int]]) -> list[list[str]]:
    chunks, chunk_size = [[]], 0
    for name, size in files:
        if chunks[-1] and chunk_size + size > args.gb_per_job * 1e9:
            chunks.append([])
            chunk_size = 0
        chunks[-1].append(name)
        chunk_size += size
    return chunks


samples = yaml.safe_load(open(REPO / "common/samples_run2.yaml"))
sample_types = {dataset: group if kind == "data" else "fastsim" if "FSMiniUL" in dataset else "mc"
                for kind, groups in samples.items() for group, datasets in groups.items() for dataset in datasets}
# UL16APV signal has central NanoAODv15, so its MiniAOD is skipped
datasets = [dataset for dataset in sample_types if re.search(args.match, dataset) and "MiniAODAPV" not in dataset]
with ThreadPoolExecutor(4) as pool:
    files_by_dataset = dict(zip(datasets, pool.map(input_files, datasets)))

lists_dir = args.outdir / "lists"
lists_dir.mkdir(parents=True, exist_ok=True)
(args.outdir / "logs").mkdir(exist_ok=True)
jobs = []
for dataset in datasets:
    primary, processed = dataset.split("/")[1:3]
    skim_dir = args.outdir / primary / processed
    skim_dir.mkdir(parents=True, exist_ok=True)
    for i, files in enumerate(split_by_size(files_by_dataset[dataset])):
        list_file = lists_dir / f"{primary}.{processed}.{i:03d}.txt"
        list_file.write_text("\n".join(files) + "\n")
        jobs.append(f"{era_of(dataset)} {sample_types[dataset]} {list_file.name} {skim_dir}/skim_{i:03d}.root")

jobs_file = args.outdir / f"{args.name}.jobs"
jobs_file.write_text("\n".join(jobs) + "\n")
(args.outdir / f"{args.name}.sub").write_text(f"""universe = vanilla
{f"max_materialize = {args.max_jobs}" if args.max_jobs else ""}
executable = {REPO}/03_skims/skim_job.sh
arguments = $(era) $(type) $(list) skim.root
request_cpus = 1
request_memory = 3000
request_disk = 12G
requirements = (OpSysAndVer == "RedHat9")
x509userproxy = /tmp/x509up_u{os.getuid()}
use_x509userproxy = True
should_transfer_files = YES
when_to_transfer_output = ON_EXIT
transfer_input_files = {REPO}/03_skims, {REPO}/common, {lists_dir}/$(list)
transfer_output_files = skim.root
transfer_output_remaps = "skim.root = $(out)"
# a failed job leaves no skim.root and is held; most failures are temporary site problems
periodic_release = NumJobStarts < 4 && (time() - EnteredCurrentStatus) > 1800
log = {args.outdir}/logs/$(Cluster).log
output = {args.outdir}/logs/$(Cluster).$(Process).out
error = {args.outdir}/logs/$(Cluster).$(Process).err
+JobBatchName = "darkhiggs_skim_{args.name}"
+project_Name = "cmssurfandturf"
queue era,type,list,out from {jobs_file}
""")
print(f"{len(datasets)} datasets, {len(jobs)} jobs -> condor_submit {args.outdir}/{args.name}.sub")
