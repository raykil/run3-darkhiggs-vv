# 01_samples

**Purpose:** DAS sample lists with event counts (AN: Data and simulated samples). Choices are in `docs/decisions.md` (D0, D2, D3).

**Inputs → outputs:** `common/das_queries.yaml` → `common/samples_<track>.yaml`

**Commands**
```bash
voms-proxy-info --timeleft            # needs a valid proxy
env/bin/python 01_samples/make_samples.py run2   # Track A
env/bin/python 01_samples/make_samples.py run3   # Track B
# lumi per UL era → common/lumi_run2.yaml (brilcalc in the brilws container, ≈ 3 min/year)
env/bin/python 01_samples/lumi.py /groups/cjessop/users/jkil/darkhiggs/lumi
```
