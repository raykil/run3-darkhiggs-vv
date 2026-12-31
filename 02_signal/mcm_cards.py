"""Generator provenance of the UL signal: MiniAODv2 dataset → McM request → ReqMgr2 StepChain Step1 (the GEN request) → its fragment.
Usage: mcm_cards.py <outdir> → <outdir>/<GEN prepid>.py, common/signal_gen_run2.yaml (ReqMgr2 needs a grid proxy)"""
import ast, json, os, pathlib, re, subprocess, sys, yaml
from concurrent.futures import ThreadPoolExecutor

MCM = "https://cms-pdmv-prod.web.cern.ch/mcm/public/restapi/requests"
REQMGR = "https://cmsweb.cern.ch/reqmgr2/data/request?name="
PROXY = os.environ.get("X509_USER_PROXY", f"/tmp/x509up_u{os.getuid()}")
CERT = ["--cert", PROXY, "--key", PROXY, "--capath", "/cvmfs/oasis.opensciencegrid.org/mis/certificates"]

def get(url, *opts):
    return subprocess.run(["curl", "-sf", *opts, url], capture_output=True, text=True, check=True).stdout

def provenance(dataset):
    workflow = json.loads(get(f"{MCM}/produces{dataset}"))["results"]["reqmgr_name"][-1]["name"]
    spec = next(iter(json.loads(get(REQMGR + workflow, *CERT))["result"][0].values()))
    gen = (spec.get("Step1") or spec["Task1"])["PrepID"]  # StepChain/Resubmission or TaskChain
    fragment = get(f"{MCM}/get_fragment/{gen}")
    (outdir / f"{gen}.py").write_text(fragment)
    points = ast.literal_eval(re.search(r"^mpoints = (\[.*\])", fragment, re.M).group(1))
    return {"gen_request": gen, "npoints": len(points), "mhs": sorted({p[1] for p in points}),
            "gridpack": re.search(r"GridpackPath = +cms\.string\('([^']+)'", fragment).group(1)}

repo = pathlib.Path(__file__).resolve().parents[1]
outdir = pathlib.Path(sys.argv[1])
signal = yaml.safe_load(open(repo / "common/samples_run2.yaml"))["signal"]
datasets = sorted(d for group, names in signal.items() if group.endswith("_mini") for d in names)
with ThreadPoolExecutor(8) as pool:
    gen = dict(zip(datasets, pool.map(provenance, datasets)))
yaml.safe_dump(gen, open(repo / "common/signal_gen_run2.yaml", "w"), width=250)

for dataset, info in gen.items():
    label = re.search(r"_ms(\d+)_", dataset)
    if label and info["mhs"] != [int(label.group(1))]:
        print(f"MISMATCH {dataset.split('/')[1]}: dataset ms{label.group(1)}, fragment mhs {info['mhs']} ({info['gen_request']})")
print(f"{len(gen)} datasets, {len({i['gen_request'] for i in gen.values()})} GEN requests")
