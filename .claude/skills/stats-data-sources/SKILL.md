---
name: stats-data-sources
description: "Where the numbers in ay's videos come from and how they are made credible, for any field (League, Valorant, CS, gaming gear, anything): source table with cloud reachability, the named methods we have validated with the check each needs, fact and name checks, fan sanity check, and which model choices go to ay first. Use for any data pull, model, stat, claim or fact check in a video."
---

> Lives in the repo at `.claude/skills/stats-data-sources/`: load it as `stats-data-sources` (the saved `anthropic-skills:stats-data-sources` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/stats-data-sources/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# stats-data-sources: numbers a fan would trust

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos; the pack carries them at the same paths (refs delta-03). Copy the method, not the content.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/stats-data-sources.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/stats-data-sources.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/stats-data-sources.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

Load with `ay-video-rules` (section 6 holds ay's rules on data; this skill is the how). Opus 5.6,
high effort for model maths and data pulls. Facts about one video's model live in that video's folder
(`<video>/MODEL-CURRENT.md` or similar), never here.

Why this exists: the data know-how sat in one video's files (League `lol-second-goat/MODEL-CURRENT.md`, psych
`psych-video/analysis/`) and in expert-video-study's cross-check table, so a new video on another game or on gear had
nothing to start from.

## 1. Sources by field (test reachability on day one; the cloud proxy refuses some hosts)
| Field | Data and facts | From the cloud |
|---|---|---|
| League pro play | Leaguepedia (lol.fandom.com, its API: results, rosters, logos), Oracle's Elixir (match CSVs), gol.gg, Riot match data, Liquipedia | Leaguepedia API works. Oracle's Elixir gives 403 (its files come through ay's PC) and gol.gg often resets. Some news sites refuse (invenglobal, dotesports, khan.co.kr gave 403): read them on ay's PC built-in browser as text, or say they weren't checked |
| League solo queue, builds | Riot patch notes, lolalytics, u.gg, op.gg | write the patch and rank filter with every number |
| Valorant | vlr.gg (matches, round by round, stats), Liquipedia, Riot patch notes | vlr.gg works and `tools/real-page-capture/` can screenshot it; Liquipedia blocks page capture (capture on ay's PC) |
| CS | HLTV, Liquipedia | hltv.org was refused (13 Dec): see the blocked list below |
| Gaming gear | the maker's spec page, rtings.com (measured), techpowerup reviews, eloshapes (shape and weight database), prices by region and date | rtings, techpowerup, eloshapes, amazon, squig.link and pcpartpicker were refused (13 Dec): see below; flag affiliate and sponsored units |
| Anything else | the primary source (the study, the official page, the company's own numbers), then a second independent one | test first |
| Other creators' claims | only as leads; CONFIRMED only when a second creator reached it independently | |

Every number in a file carries its source, the date checked and the filter (patch, split, region, rank).

**Hosts known blocked from the cloud (13 Dec, this environment's proxy refused them):** rtings.com,
techpowerup.com, eloshapes.com, reddit.com, youtube.com, amazon.com, hltv.org, squig.link, pcpartpicker.com,
pricespy.co.uk, uk.pcpartpicker.com, logitechg.com, razer.com.
`kit/setup_check.py` tests the data sites (WARN, not FAIL) on day one; test any other host before relying on it.

**A refused host stays refused until ay changes the setting AND a new session starts.** Only ay can allow a host:
the cloud environment's network settings (link text "Project settings > Environment", QUESTIONS.md Q6 has the exact
host list to send for a gear video). A thread that was already running when ay allowed it keeps getting 403: say so,
and start a fresh thread for the pull. Meanwhile, and whenever a host stays refused:
1. Read the page as text through the **built-in browser on ay's PC** (the `Claude_Browser` tools: `navigate`, then
   `get_page_text`; the `built-in-browser` skill covers it). Never ay's own Chrome for this, never a video tab or a
   video site, never take focus, nothing downloaded without ay's typed OK.
2. Save the page text plus a screenshot as the source in the shared folder: `<video>/data/sources/<site>-<date>.md`
   (URL, date read, the text) and `<site>-<date>.png`, and a SOURCES.md row.
3. A source read neither way is marked "not checked", never quoted from memory.

**UK prices (titles in pounds):** test reachability first in the thread that needs them (setup_check tests the
first two; refused = built-in browser route or Q6): PriceSpy UK (pricespy.co.uk, price history), PCPartPicker UK
(uk.pcpartpicker.com), and the maker's own UK store (for example logitechg.com/en-gb, razer.com/gb-en). All four were
refused from this environment on 13 Dec, so expect to ask ay. Write the price, the shop, the date and "UK" with every number; prices move,
so read them in the week the script locks.

## 2. Named methods we have used, with the check each needs
Never plain KDA, gold difference or a raw win rate as proof. Name the method on screen and in the line, explain it once
with a worked example (MachineLoLing style: show the working, sample and source said, one limit, a baseline).
| Method | What it answers | Check before it goes in a script |
|---|---|---|
| Elo with opponent strength (region-corrected) | how strong a team or player was against who they faced | back-test: does it predict held-out results better than a coin and than seeding |
| Win probability and win probability added (WPA) | how much one moment or player moved the result | the model's predicted chances match real outcomes in buckets (calibration) |
| Plus-minus / RAPM-style impact | a player's effect with teammates held equal | stable across splits; shrink small samples |
| Shrinkage toward the average | stops a 5-game player topping a list | say the cut-off and why (low samples swing) |
| Monte Carlo | how likely a run or bracket was | run count and the input chances written down |
| Title credit and difficulty | how much a title says about a player | every weight is ay's call (below) |
| Confidence ranges (95%) | how sure a gap is | a gap inside the range is said as "too close to call", never "no difference" |
| Spec against performance (gear) | does a spec change a measured result | measured numbers only (rtings, lab tests), never the maker's marketing claim as the result |

## 3. Fact and name checks (ay talks by voice, names get misheard)
- Every name, team, product and title is checked on a real source for the field before it reaches a script or the
  screen, and every dated label is checked for the date it claims ("world champions", "MVP", "GOAT" at that time).
- Flag cross-era comparisons honestly (patches, formats, team counts changed): say it in the line once.
- "The data says" versus "my guess": never invent a stat or a quote; exact figures, no "about" before a number that
  is shown; a percentage gap is never "points".

## 4. Fan sanity check
Before any result goes in a script, list the 3-5 things fans of this niche "know" and check the result against them.
A number that looks wrong to a viewer is either cut or explained on screen. The League GOAT model once ranked a
player fans laughed at; the fix was an audit against what fans know, not a new weight.

## 5. What goes to ay first
Every judgement call inside a model (caps, weights, cut-offs, which events count, player or product pools) goes to ay
as a question with a pick BEFORE it is applied, through the coordinator, on the one approvals list. Unanswered after
one round, the pick is applied as a switch and named (ay-project-workflow section 4). Once ay answers, never re-ask.

## 6. Files for each video
- `<video>/data/` raw pulls with a SOURCES.md (URL, date, filter, row count).
- `<video>/MODEL-CURRENT.md`: the one source of truth for the model (method, inputs, weights with ay's words, results,
  the back-test), updated in place; older versions archived.
- `<video>/FACTS-LOG.md`: every fact in the script with its source and date; the council and the fact seat check it.
