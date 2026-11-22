import json, re, subprocess, sys, yaml
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

repo = Path(__file__).resolve().parents[1]

def das(query):
    out = subprocess.run(["dasgoclient", "-json", f"-query={query}"], capture_output=True, text=True, check=True).stdout
    return json.loads(out)

def summary(dataset):
    info = next(d for row in das(f"summary dataset={dataset}") for d in row["summary"])
    return {"nevents": info["nevents"], "nfiles": info["nfiles"], "size_gb": round(info["file_size"] / 1e9, 1)}

def resolve(spec):
    patterns = spec["query"] if isinstance(spec["query"], list) else [spec["query"]]
    patterns = [p if p.startswith("/") else f"/{p}/{campaign}" for p in patterns]
    names = {r["dataset"][0]["name"] for p in patterns for r in das(f"dataset dataset={p}")}
    exclude = "|".join(filter(None, [r"(BTV|JME)Nano", spec.get("exclude")]))
    latest = {n if spec.get("all_versions") else re.sub(r"-v\d+/", "/", n): n for n in sorted(names) if not re.search(exclude, n)}
    names = sorted(latest.values())
    with ThreadPoolExecutor(8) as pool:
        return dict(zip(names, pool.map(summary, names)))

track = sys.argv[1]
queries = yaml.safe_load(open(repo / "common/das_queries.yaml"))[track]
campaign = queries.pop("mc_campaign")
samples = {kind: {name: resolve(spec) for name, spec in group.items()} for kind, group in queries.items()}
yaml.safe_dump(samples, open(repo / f"common/samples_{track}.yaml", "w"), width=200)
