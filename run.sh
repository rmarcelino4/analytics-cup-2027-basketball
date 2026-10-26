#!/usr/bin/env bash
# Full pipeline of the basketball entry. Needs: the movesync package installed,
# the SkillCorner basketball open data (SKILLCORNER_BASKETBALL=<.../opendata-basketball/data>,
# default ../opendata-basketball-main/data). Runtime on a laptop: ~15 min.
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python}
# the method lives in the movesync package; a snapshot is vendored here (vendor/movesync), the
# development repository is https://github.com/rmarcelino4/movesync
$PY -c "import movesync" 2>/dev/null || $PY -m pip install -e vendor/movesync
$PY scripts/analysis_basketball.py
$PY scripts/analysis_splithalf.py
$PY scripts/analysis_shots.py
$PY scripts/figures.py
$PY scripts/make_play_animation.py 114243 --drive-index 9 --out outputs/media/drive.gif
echo "basketball entry: done"
