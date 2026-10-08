#!/usr/bin/env python3
"""Basketball: who moves whom, across the 10 ACB games, built with the generic
`movesync.events` API (anchors -> dyad_lead -> summarise).

Dyads with a known relationship from the Game Intelligence tables:
  * matchups   : attacker vs the defender assigned to them;
  * touches    : ball handler vs own defender, vs teammates, vs other defenders
                 (catch = no dribble, dribble = at least one);
  * picks      : ball handler vs screener, screener vs screener's defender (+-1.5 s);
  * drives     : driver vs their defender; closeouts: ball handler vs closing defender.
Run filters r0 (all synchronous runs), r1 (>= 1 s), r2 (>= 2 s); bootstrap CI
clustered by game.
Usage: python scripts/analysis_basketball.py
"""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _paths import GAMES, ANALYSIS, ROOT
from movesync import SyncConfig, BALL_ID
from movesync.cache import couplings_for
from movesync.events import anchors_from_events, dyad_lead, expand_partners, summarise
from movesync.io.skillcorner_basketball import HZ, load_game

RUNS = {"r0": 0.0, "r1": 1.0, "r2": 2.0}
BK = dict(start="startFrame", end="endFrame")


def anchors_for(m, ev: dict) -> pd.DataFrame:
    team_of = dict(zip(m.players.player_id, m.players.team_id))
    out = []
    a = anchors_from_events(ev["matchups"], a="offPlayerId", b="defPlayerId", **BK); a["label"] = "attacker vs assigned defender"; a["kind"] = ""; out.append(a)
    t = ev["touches"]; t = t[(t.endFrame - t.startFrame) >= HZ]
    base = anchors_from_events(t.assign(_b=-1), a="playerId", b="_b", keep=["numDribbles", "defenderId"], **BK)
    base["kind"] = np.where(base.numDribbles.fillna(0) == 0, "catch", "dribble")
    allp = expand_partners(base.drop(columns=["numDribbles"]), m, "all")
    same = allp.a.map(team_of) == allp.b.map(team_of)
    own = allp.defenderId.notna() & (allp.b == allp.defenderId.fillna(-1).astype(int))
    allp["label"] = np.where(same, "ball handler vs teammate", np.where(own, "ball handler vs own defender", "ball handler vs other defender"))
    out.append(allp.drop(columns=["defenderId"]))
    p = ev["picks"].copy(); p["startFrame"] = p.frame - int(1.5 * HZ); p["endFrame"] = p.frame + int(1.5 * HZ)
    x = anchors_from_events(p, a="ballhandlerId", b="screenerId", **BK); x["label"] = "ball handler vs screener (pick)"; x["kind"] = ""; out.append(x)
    x = anchors_from_events(p, a="screenerId", b="screenerDefId", **BK); x["label"] = "screener vs screener's defender (pick)"; x["kind"] = ""; out.append(x)
    x = anchors_from_events(ev["drives"], a="ballhandlerId", b="ballhandlerDefId", **BK); x["label"] = "driver vs own defender (drive)"; x["kind"] = ""; out.append(x)
    x = anchors_from_events(ev["closeouts"], a="ballhandlerId", b="ballhandlerDefId", **BK); x["label"] = "ball handler vs closing defender (closeout)"; x["kind"] = ""; out.append(x)
    return pd.concat(out, ignore_index=True)


def main():
    cfg = SyncConfig(hz=HZ, window_s=2.0, cmin=0.99, tau_max_s=2.0)
    parts, t0 = [], time.time()
    for d in sorted(GAMES.glob("*")):
        if not d.is_dir() or d.name.startswith(".") or not (d / f"{d.name}_tracking_data.jsonl.gz").exists():
            continue
        m = load_game(d, verbose=False)
        cps = couplings_for(m, cfg, ROOT / "outputs" / "cache")
        anchors = anchors_for(m, m.meta["events"])
        for tag, min_run in RUNS.items():
            t = dyad_lead(m, cps, anchors, cfg, min_run_s=min_run); t["run"] = tag; parts.append(t)
        print(f"game {m.match_id} ({time.time()-t0:.0f}s)")
    df = pd.concat(parts, ignore_index=True); df["kind"] = df.kind.fillna("")
    df.to_csv(ANALYSIS / "dyad_rows.csv", index=False)
    summ = summarise(df, by=["label", "kind", "run"], seed=3).rename(columns={"lead_share": "a_leads", "n_anchors": "n_dyads", "n_clusters": "n_games"})
    summ.to_csv(ANALYSIS / "dyad_summary.csv", index=False)
    pd.set_option("display.width", 220)
    print(summ[summ.run == "r0"].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
