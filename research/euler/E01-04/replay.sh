#!/usr/bin/env bash
#SBATCH --job-name=poy-e01-04-euler
#SBATCH --partition=normal.4h
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=512M
#SBATCH --time=00:05:00
#SBATCH --no-requeue
set -euo pipefail
out=${1:?Supply private output directory}
export PYTHONDONTWRITEBYTECODE=1
module load stack/2025-06 gcc/12.2.0 node-js/22.4.0
node --version
python3 --version
node pilot.js > "$out/e00.json"
cmp results.json "$out/e00.json"
python3 -m unittest discover -s research/euler/E01-04 -v
python3 -m unittest discover -s coordination -v
for name in geometry previous_check recovery; do
    python3 "research/euler/E01-04/$name.py" > "$out/$name.json"
done
sha256sum "$out"/{e00,geometry,previous_check,recovery}.json
