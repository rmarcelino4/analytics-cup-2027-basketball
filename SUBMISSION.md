# Pretalx submission sheet (fill in on submission day)

Deadline: submissions close **2026-12-19 00:01 UTC** (01:01 in Lisbon). Target: submit by 11 December.

| Field | Value |
|---|---|
| Regional competition | Europe (final in Paris, 17 February 2027) |
| Sport | Basketball (Liga Endesa ACB 2025/26) |
| Title | Who moves whom: the ball moves the defence, the floor moves the ball |
| Team | Rui Marcelino (individual) |
| YouTube video (≤ 3 min, voiced by the author; updated requirement of 10 Nov 2026) | https://youtu.be/hHX7Qtvs16A |
| Public GitHub repository | https://github.com/rmarcelino4/analytics-cup-2027-basketball |
| Licence | MIT (`LICENSE.md`) |
| Method package | https://github.com/rmarcelino4/movesync (also vendored in `vendor/movesync`) |

## Abstract (if the form asks for one)

From broadcast tracking alone, movesync reads for every pair of players who moved first: the sign of the delay at which their directions of motion align. Inside the windows SkillCorner's Game Intelligence tables define (matchups, touches, drives, picks, closeouts) it counts how often the first-named player moved first, with chance exactly 0.5 and confidence intervals clustered by game. Across the 10 ACB games the answer follows the ball: a driver moves their defender first 91% of the time, a dribbler 77%, any attacker against the defender guarding them 68% with a 0.15 s reaction delay, a screener the screener's defender 60%; while the player who receives a pass is the last to move (33 to 38%), because the floor has already reacted to the pass. A player's lead share holds from one half to the next. The same package serves the football entry, and any event table can be turned into a question in three lines.

## Checklist (from the Pretalx instructions and the rules)

- [ ] Registered for the Europe competition; football and basketball submitted as two separate proposals
- [ ] Repository public, `LICENSE.md` present, no competition data committed (`outputs/tables*`, `outputs/cache`, pose parquet ignored)
- [ ] README ≤ 1000 words, ≤ 2 figures or tables in total (checked: `python -c "import re;print(len(re.findall(r'\S+', open('README.md').read())))"`)
- [ ] `run.sh` reproduces every number in a clean environment (tested on a fresh virtualenv on another machine)
- [ ] Video (≤ 3 min, public on YouTube, presented and voiced by the author) covering, in order: what you did; why you chose this problem; how you approached and solved it; implications and open-source potential
- [ ] README aligned with the video's four points, in the author's own words (sections: Why this problem / How / What was found / Implications and open-source potential / Reproduce)
- [ ] Only SkillCorner open data used; the 2020 method and the earlier private implementation disclosed in the README
- [ ] Permissions from FPF and University of Maia to publish the code and appear in the video
- [ ] Able to attend the Paris final in person on 17 February 2027
