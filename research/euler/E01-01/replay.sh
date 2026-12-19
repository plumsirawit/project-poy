#!/usr/bin/env bash
# Submit from the repository root. Keep Slurm logs and run outputs private.
#SBATCH --job-name=poy-e01-01
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=512M
#SBATCH --time=00:02:00
#SBATCH --no-requeue
set -euo pipefail

output_dir=${1:?Supply an existing private output directory}
export PYTHONDONTWRITEBYTECODE=1
module load stack/2025-06 gcc/12.2.0 node-js/22.4.0
node --version
python3 --version
sha256sum pilot.js results.json research/euler/E01-01/{reference.py,workflows.py,test_reference.py,replay.sh}
/usr/bin/time -p node pilot.js > "$output_dir/e00-reproduced.json"
cmp results.json "$output_dir/e00-reproduced.json"
/usr/bin/time -p python3 -m unittest discover -s research/euler/E01-01 -v
/usr/bin/time -p python3 -m unittest discover -s coordination -v
/usr/bin/time -p python3 research/euler/E01-01/reference.py > "$output_dir/scalar.json"
python3 research/euler/E01-01/workflows.py > "$output_dir/workflows.json"
sha256sum "$output_dir"/{e00-reproduced,scalar,workflows}.json
if [[ -f research/euler/E01-01/scalar.json ]]; then
    cmp research/euler/E01-01/scalar.json "$output_dir/scalar.json"
fi
