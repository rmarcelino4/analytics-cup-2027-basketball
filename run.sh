#!/bin/zsh
# Full pipeline of the basketball entry. Needs: the movesync package installed,
# the SkillCorner basketball open data (SKILLCORNER_BASKETBALL=<.../opendata-basketball/data>,
# default ../opendata-basketball-main/data). Runtime on a laptop: ~12 min.
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python}
$PY scripts/analysis_basketball.py
$PY scripts/analysis_splithalf.py
$PY scripts/figures.py
$PY scripts/make_play_animation.py 114243 --drive-index 9 --out outputs/media/drive.gif
echo "basketball entry: done"
