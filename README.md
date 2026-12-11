# Who moves whom: the ball moves the defence, the floor moves the ball

*Analytics Cup 2.0 entry, basketball (Liga Endesa ACB 2025/26, SkillCorner open data, 10 games). From broadcast tracking alone, for every pair of players, it reads who moved first, and the answer follows the ball with a precision that SkillCorner's own event tables make verifiable.*

## Why this problem

In a possession, who reacts to whom? The intuition is that the ball handler dictates and defenders respond. But five players move at once off the ball, and a pass goes to a player who has already moved. This entry measures the direction of precedence between every pair and tests it against the Game Intelligence tables: who is guarding whom, who is dribbling, driving, screening, closing out.

## How: the method in one paragraph

For every pair, directions of motion are compared over a 2 s window, allowing a delay of up to ±2 s. When the directions align almost perfectly (correlation ≥ 0.99) the pair is in a *highly correlated segment*, and the sign of the best delay says who moved first (Marcelino et al., 2020). Inside any interval from the event tables (a matchup, a touch, a drive) the **lead share** is how often the first-named player moved first, with chance exactly 0.5. The `movesync` package does this with one kernel for SkillCorner's basketball (25 fps) and football (10 fps) data, and for anything kloppy can load.

New relative to the 2020 paper: the direction of the delay as the primary quantity, event-anchored dyads as ground truth, a null model that keeps each player's own movement and destroys the coupling, and a second sport. Broadcast tracking is heavily smoothed, so the *amount* of synchrony is only modestly above chance and is never used as a headline; the *direction* survives the null and is what every number below rests on.

![Figure 1: arrows point to the player who moves first](outputs/media/drive.gif)

*Figure 1. A drive. An arrow points to the player who moves first (ringed); its tail is the player who follows. Only runs of 2 s or more are drawn.*

## What was found (10 games, 95% CI clustered by game; chance 0.50)

**The more the ball is in your hands, the more you move the defence (Fig. 2A).** A driver moves their defender first 91% of the synchronous time [87, 94]; a dribbler 77% [75, 79]; any attacker against the defender assigned to them 68% [67, 69], with a mean reaction delay of 0.15 s. A screener moves the screener's defender 60% [55, 66]. A defender closing out is reacting to the ball handler 77% of the time [65, 90].

**The player who receives a pass is the last to move.** Against teammates, a player who has just caught the ball and not dribbled moves first only 38% of the time [33, 43]; against the other defenders, 33% [26, 41]. By the time the ball arrives, the rest of the floor has already reacted to the pass. While dribbling, the handler neither leads nor follows teammates (49%).

**It is a player property within a game (Fig. 2B).** A player's lead share against opponents in the first half correlates 0.27 [0.14, 0.38] with the second half (n = 202 player-games), 0.24 against teammates; Spearman-Brown reliability for a full game is 0.39 to 0.42. With 18 teams in 10 games no player repeats across games, so between-game stability is left for a larger sample; the football entry, where players repeat, finds it.

![Figure 2](outputs/figures/fig2.png)

*Figure 2. (A) Share of synchronous time in which the first-named player moves first, by dyad type. (B) Lead share vs opponents, first vs second half of the same game.*

## Implications and open-source potential

The matchup, drive and closeout tables say *what* happened; the delay sign says *who initiated it*, with a reaction time attached. That is a defensive-reactivity number per player (who gets moved, who moves), a check on screen quality (did the screener actually move the defender), and a description of offensive flow (the ball follows the floor). Two things it does not do, and this was checked. Moving the defender in the 3 s before a shot does not predict contest level, closest-defender distance or SkillCorner's shot quality (r between −0.01 and −0.08 over 344 to 362 shots): who initiates and how good the shot is are different questions. And precedence is not causation: the pass that reaches a player is one reason the receiver moves last. Across 27 detector settings (window, threshold, delay range) the attacker-leads share stays between 0.63 and 0.74, and 0.65 when extrapolated positions are included (`outputs/analysis/sensitivity*.csv`). 

The method is a package, `movesync` (MIT, vendored here, developed at github.com/rmarcelino4/movesync): one kernel for basketball and football, a reader for anything kloppy loads, an events API in which any event table becomes anchors, a shifted-null generator and a cache. `notebooks/ask_a_new_question.ipynb` runs three new questions over the 10 games in seconds (pick-and-roll by coverage, closeouts by the handler's next action, rebounds against the floor). The next step is a pull request into an existing package, so that direction and delay become standard columns next to the positions.

## Reproduce

```bash
git clone https://github.com/rmarcelino4/analytics-cup-2027-basketball.git && cd analytics-cup-2027-basketball
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python -m movesync.fetch_data --dest data --basketball    # SkillCorner open data, ~340 MB
export SKILLCORNER_BASKETBALL=$PWD/data/opendata-basketball/data
./run.sh      # dyad analysis, split-half, shots check, figure 2, animation (~15 min on a laptop)
```

Each step is a plain script in `scripts/`; `outputs/analysis/` holds every number above as CSV. Python ≥ 3.10, CPU only, no proprietary software. Only the SkillCorner open data are used. All code was written for this competition; the kernel re-implements the author's published 2020 method, and an earlier private implementation for a different dataset was neither used nor copied.

## Licence and citation

MIT. Please cite this repository and Marcelino et al. (2020), *Chaos, Solitons & Fractals* 138:109831, doi:10.1016/j.chaos.2020.109831.
