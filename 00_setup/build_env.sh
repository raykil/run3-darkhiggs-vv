#!/bin/bash
set -e
cd "$(dirname "$0")/.."
conda env create -p env -f 00_setup/environment.yml
