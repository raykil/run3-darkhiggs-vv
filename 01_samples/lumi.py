"""Integrated luminosity per UL era: brilcalc (brilws container, off-site `-c web`) on the UL golden JSONs with normtag_PHYSICS.
Usage: lumi.py <outdir>  → <outdir>/brilcalc_<year>.csv (per run, reused if present), common/lumi_run2.yaml"""
import csv, os, pathlib, subprocess, sys, yaml

IMAGE = "/cvmfs/unpacked.cern.ch/gitlab-registry.cern.ch/cms-cloud/brilws-docker:3.9.4"
NORMTAG = "/cvmfs/cms-bril.cern.ch/cms-lumi-pog/Normtags/normtag_PHYSICS.json"
DC = "/cvmfs/cms-griddata.cern.ch/cat/metadata/DC"
GOLDEN = {
    2016: f"{DC}/Collisions16/2026-05-28/13TeV/Legacy_2016/Cert_271036-284044_13TeV_Legacy2016_Collisions16_JSON.txt",
    2017: f"{DC}/Collisions17/2026-05-28/13TeV/Legacy_2017/Cert_294927-306462_13TeV_UL2017_Collisions17_GoldenJSON.txt",
    2018: f"{DC}/Collisions18/2026-05-28/13TeV/Legacy_2018/Cert_314472-325175_13TeV_Legacy2018_Collisions18_JSON.txt",
}
# 2016F is split by run, not at one boundary: these golden runs are in the post-VFP (non-HIPM) UL datasets (DAS)
POSTVFP_2016F = {278769, 278801, 278802, 278803, 278804, 278805, 278808}

def era(year, run):
    if year != 2016:
        return f"UL{year % 100}"
    return "UL16" if run in POSTVFP_2016F or run > 278808 else "UL16APV"

outdir = sys.argv[1]
recorded_pb = {}
for year, golden in GOLDEN.items():
    out = f"{outdir}/brilcalc_{year}.csv"
    if not os.path.exists(out):
        subprocess.run(["apptainer", "exec", "-B", f"/cvmfs,{outdir}", "--env", "PYTHONUSERBASE=/home/bril/.local", IMAGE,
                        "brilcalc", "lumi", "-c", "web", "-b", "STABLE BEAMS", "-u", "/pb",
                        "--normtag", NORMTAG, "-i", golden, "-o", out], check=True)
    for row in csv.reader(line for line in open(out) if not line.startswith("#")):
        key = era(year, int(row[0].split(":")[0]))
        recorded_pb[key] = recorded_pb.get(key, 0) + float(row[-1])

lumi = {key: {"lumi_fb": round(pb / 1000, 3), "golden_json": GOLDEN[2000 + int(key[2:4])]} for key, pb in recorded_pb.items()}
lumi["normtag"], lumi["brilws_image"] = NORMTAG, IMAGE
yaml.safe_dump(lumi, open(pathlib.Path(__file__).parents[1] / "common/lumi_run2.yaml", "w"), width=200, sort_keys=False)
print({key: v["lumi_fb"] for key, v in lumi.items() if isinstance(v, dict)})
