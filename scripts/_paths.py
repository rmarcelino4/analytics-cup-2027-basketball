"""Where things are. Override the data root with SKILLCORNER_BASKETBALL=<.../opendata-basketball/data>."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("SKILLCORNER_BASKETBALL", ROOT.parent / "opendata-basketball-main" / "data"))
GAMES = DATA / "matches"
ANALYSIS = ROOT / "outputs" / "analysis"
FIGURES = ROOT / "outputs" / "figures"
MEDIA = ROOT / "outputs" / "media"
for d in (ANALYSIS, FIGURES, MEDIA):
    d.mkdir(parents=True, exist_ok=True)
