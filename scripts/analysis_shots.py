#!/usr/bin/env python3
"""Does moving the defender before the shot show up in the shot?

For every field-goal attempt: the shooter's lead share against the closest
defender at release (and against the assigned matchup defender when known)
in the 3 s before release, from the frame-level coupling. Related to the
contest level, closest-defender distance and SkillCorner's shotQuality, with
game-clustered bootstrap CIs. Chance for the lead share is 0.5.
Usage: python scripts/analysis_shots.py [--window-s 3]
"""
import argparse, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _paths import GAMES, ANALYSIS
from movesync import SyncConfig, BALL_ID
from movesync.core import pairwise
from movesync.io.skillcorner_basketball import HZ, load_game


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--window-s", type=float, default=3.0)
    a = ap.parse_args()
    cfg = SyncConfig(hz=HZ, window_s=2.0, cmin=0.99, tau_max_s=2.0)
    rows = []; t0 = time.time()
    for d in sorted(GAMES.glob("*")):
        if not d.is_dir() or d.name.startswith(".") or not list(d.glob("*_tracking_data.jsonl.gz")):
            continue
        m = load_game(d, verbose=False); ev = m.meta["events"]
        shots, mu = ev["shots"], ev["matchups"]
        for per, seg in sorted(m.segments.items()):
            cp = pairwise(seg, cfg); sync = cp.sync(cfg.cmin) & cp.together
            idx = {(int(i), int(j)): k for k, (i, j) in enumerate(cp.pairs)}
            for s in shots[shots.period == per].itertuples():
                sh = int(s.shooterId); f1 = int(s.startFrame) - seg.frame0; f0 = max(f1 - int(a.window_s * HZ), 0)
                cands = {}
                if pd.notna(s.closestDefId):
                    cands["closest"] = int(float(s.closestDefId))
                mm = mu[(mu.period == per) & (mu.offPlayerId == sh) & (mu.startFrame <= s.startFrame) & (mu.endFrame >= s.startFrame)]
                if len(mm):
                    cands["assigned"] = int(mm.iloc[0].defPlayerId)
                for kind, dfn in cands.items():
                    key = (min(sh, dfn), max(sh, dfn)); k = idx.get(key)
                    if k is None:
                        continue
                    msk = sync[k, f0:f1 + 1]; n = int(msk.sum())
                    tau = cp.tau[k, f0:f1 + 1][msk]
                    if key[0] != sh:
                        tau = -tau
                    rows.append(dict(game=m.match_id, shot=s.id, kind=kind, shooter=sh, defender=dfn, sync=n,
                                     lead=int((tau > 0).sum()), follow=int((tau < 0).sum()),
                                     lead_share=((tau > 0).sum() / max(1, (tau != 0).sum())) if n else np.nan,
                                     outcome=bool(s.outcome), three=bool(s.three), contest=s.contestLevel, contested=bool(s.contested),
                                     closest_dist_m=float(s.closestDefDist) * 0.3048 if pd.notna(s.closestDefDist) else np.nan,
                                     shot_quality=float(s.shotQuality) if pd.notna(s.shotQuality) else np.nan,
                                     shot_type=s.shotType, catch_and_shoot=bool(s.catchAndShoot), dribbles=s.dribblesBefore))
        print(f"game {m.match_id} ({time.time()-t0:.0f}s)")
    df = pd.DataFrame(rows); df.to_csv(ANALYSIS / "shots_lead.csv", index=False)
    pd.set_option("display.width", 200)
    rng = np.random.default_rng(2)
    def ci(d, col):
        games = d.game.unique(); vals = []
        for _ in range(1000):
            pick = rng.choice(games, len(games), replace=True); vals.append(pd.concat([d[d.game == g] for g in pick])[col].mean())
        return d[col].mean(), np.percentile(vals, 2.5), np.percentile(vals, 97.5)
    for kind in ("closest", "assigned"):
        d = df[(df.kind == kind) & (df.sync > 0)]
        print(f"\n{kind} defender: {len(d)} shots with synchrony in the {a.window_s:.0f} s before release "
              f"(of {int((df.kind == kind).sum())}); shooter leads {ci(d, 'lead_share')[0]:.3f} [{ci(d,'lead_share')[1]:.3f}, {ci(d,'lead_share')[2]:.3f}]")
        for col, groups in (("contest", ["open", "light", "average", "plus", "blocked"]), ("contested", [False, True]), ("catch_and_shoot", [False, True]), ("outcome", [False, True])):
            print(f"  by {col}:")
            for g in groups:
                s = d[d[col] == g]
                if len(s) >= 15:
                    m_, lo, hi = ci(s, "lead_share"); print(f"    {str(g):8s} n={len(s):4d} shooter leads {m_:.3f} [{lo:.3f}, {hi:.3f}]  sq={s.shot_quality.mean():.1f}  dist={s.closest_dist_m.mean():.2f} m")
        ok = d.dropna(subset=["shot_quality"])
        print(f"  corr(lead_share, shotQuality) r={np.corrcoef(ok.lead_share, ok.shot_quality)[0,1]:.3f}; corr(lead_share, closest dist) r={np.corrcoef(ok.lead_share, ok.closest_dist_m)[0,1]:.3f} (n={len(ok)})")
        # split by whether the shooter led (>0.5) vs followed (<0.5)
        led, fol = d[d.lead_share > 0.5], d[d.lead_share < 0.5]
        print(f"  shooter led: n={len(led)} contested {led.contested.mean():.3f} sq {led.shot_quality.mean():.1f} dist {led.closest_dist_m.mean():.2f} | shooter followed: n={len(fol)} contested {fol.contested.mean():.3f} sq {fol.shot_quality.mean():.1f} dist {fol.closest_dist_m.mean():.2f}")


if __name__ == "__main__":
    main()
