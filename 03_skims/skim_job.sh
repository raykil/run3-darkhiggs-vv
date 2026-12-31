#!/bin/bash
# Usage: skim_job.sh <skim.py arguments>, from a directory holding 03_skims/ and common/
export X509_CERT_DIR=/cvmfs/oasis.opensciencegrid.org/mis/certificates  # worker /etc/grid-security can be stale
source /cvmfs/sft.cern.ch/lcg/views/LCG_108/x86_64-el9-gcc13-opt/setup.sh
python3 03_skims/skim.py "$@"
