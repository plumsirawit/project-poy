#!/usr/bin/env bash
#SBATCH --job-name=poy-e01-03-euler
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=512M
#SBATCH --time=00:02:00
#SBATCH --no-requeue
set -euo pipefail
out=${1:?Supply a private output directory}
export PYTHONDONTWRITEBYTECODE=1
module load stack/2025-06 gcc/12.2.0 node-js/22.4.0
node --version
python3 --version
node pilot.js > "$out/e00.json"
cmp results.json "$out/e00.json"
python3 -m unittest discover -s research/euler -v
python3 -m unittest discover -s coordination -v
python3 research/euler/geometry.py > "$out/geometry.json"
python3 research/euler/recovery.py > "$out/recovery.json"
for name in geometry recovery; do
    if [[ -f "research/euler/$name.json" ]]; then
        cmp "research/euler/$name.json" "$out/$name.json"
    fi
done
sha256sum "$out"/{e00,geometry,recovery}.json
