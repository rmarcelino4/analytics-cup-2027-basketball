#!/bin/zsh
# Full pipeline of the basketball entry. Needs: the movesync package installed,
# the SkillCorner basketball open data (SKILLCORNER_BASKETBALL=<.../opendata-basketball/data>,
# default ../opendata-basketball-main/data). Runtime on a laptop: ~15 min.
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python}
# the method lives in the movesync package; install the tagged release if it is missing
$PY -c "import movesync" 2>/dev/null || $PY -m pip install "movesync @ git+https://github.com/rmarcelino4/movesync.git@v0.1.0"
$PY scripts/analysis_basketball.py
$PY scripts/analysis_splithalf.py
$PY scripts/analysis_shots.py
$PY scripts/figures.py
$PY scripts/make_play_animation.py 114243 --drive-index 9 --out outputs/media/drive.gif
echo "basketball entry: done"
