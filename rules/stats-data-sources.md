# stats-data-sources: live rules

Read at the start of any thread that loads `stats-data-sources`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Section 1, sources and pulls (21 Dec)
- **Oracle's Elixir returns 403 from the cloud.** Its yearly match files come through ay's PC in one background
  download, then a compressed copy goes in the shared folder. gol.gg is unreliable from the cloud: a
  spot check, never the main source.
- **Leaguepedia also holds Riot's match timelines** (gold and XP per minute, map positions, every kill and objective)
  for Worlds from 2014 and MSI from 2015, on its V4 and V5 data pages: wiki API, `prop=revisions`. Expect gaps, and write
  down which events are missing before a claim says "ever" or "all".
- **Every scraper is polite and anonymous:** a generic User-Agent (never ay's handle or email), 1 to 2 seconds between
  requests, a longer wait after a rate limit, and every page cached so a rerun is free.
- **Liquipedia shows a player's current role only.** Earlier roles (a past in-game leader, a role swap) need a sourced row
  in a hand-made file, each with its link.
- **Merge player names before counting anything.** The same player appears under different capitals, old names and
  disambiguation tags. Lowercase key, redirects applied, one display name; then list players with a suspiciously short
  record and check them. Do the same for teams that changed name, or a rating restarts from zero.
- **Never assume column order.** Match a pick, a side or a result to its team by name, not by "team 1 is blue".
- **Coverage table first.** Before any score, count what share of games has each stat by year, league and role. A stat
  that starts in 2020 quietly punishes older players; fix it (scale each era to the same level, or leave the stat out) and
  say so in the model file.
- **Check a column's scale across years** (average and maximum per year). A provider can change what a column means.
- **Know when a number was taken.** Whole-game totals are never used as if they were known at 15 minutes.

## Section 2, checks that caught a wrong answer (21 Dec)
Each of these gave a confident false result once. Run the ones that fit before a claim reaches a script.
- **Test on data the model never saw, against a dumb baseline.** Hold out whole seasons or events, and report our score
  next to the simplest rival (win rate, gold only, seeding). If the gain is tiny, say so.
- **Region or league claims:** one Elo pool underrates the gap between regions that rarely meet. Learn a region offset
  only from earlier international games, then test it on the next event. "Plays bigger abroad" without that is not a claim.
- **Elo is too sure of big favourites in a long series.** Check predicted against real results in buckets and correct it
  before saying a favourite "underperformed".
- **Is the spread bigger than chance?** Before ranking players on a small-sample skill (clutch, comebacks, series
  results), compare the spread between players with the spread chance alone would give, and see whether half a player's
  games predict the other half. If not, it can be a list of what happened, never a trait.
- **Momentum and tilt:** a team that is losing a series was often weaker than its rating. Compare with a model that keeps
  learning during the series, not with the rating from before it.
- **Compare a player with himself.** Pick, comfort and experience effects flip when stronger players do more of one thing.
  Same player, same month, same level of opponent.
- **Winning causes stats.** Whole-game CS, damage share and kill participation rise because a team is ahead. Measure
  before the result is shaped, or hold the game state equal.
- **Show every earlier window, not the handy one.** "Since the rule change" is compared with all past periods of the
  same length, or the change may only be a return to normal.
- **Move the cut-off.** Try at least two other definitions (days, games, thresholds). A finding that lives on one of them
  is dropped or called a hint.
- **Pick the baseline that fits the question.** "How hard was this run" uses the opponents only; "how unlikely was it for
  them" uses the team's own rating too. Never show one as the other.
- **Plus-minus cannot split a line-up that never changes.** Teammates who always play together share one number: lean on
  box scores for that split, and say the limit.
- **Never show one input of a model alone.** With overlapping inputs a single weight can point the wrong way.
- **Rate or total, said out loud.** "Per ten series" is spoken and written on the graph; viewers read a rate as a total.
- **Middle player 50, best player 100** keeps the real gaps in a category score. Percentiles squash the greats together.

## Sections 4 to 6, audits and versions (21 Dec)
- **Two audits, not one.** The maths audit (rebuild from raw data, sanity tests, double counts) and the fan audit are
  separate passes with separate lists. A clean code audit has missed what any fan would have seen.
- **Fan audit format:** every claim and ranking gets OK or CLASH, how strong, and why. A clash is a search for missing data or
  a flaw in the method. It is never a reason to nudge a weight until the wanted name wins.
- **Sanity tests that belong to every ranking:** more titles never lower a score; a copy of the best player with more of
  everything ranks first; each title is credited once per player; the live result rebuilds exactly from raw data.
- **Stress it:** 1,000 reruns with every weight moved up to 30 percent, and the exact weight where first place changes.
- **Audit the whole script claim by claim before ay records:** Strong, OK, Weak or Fails, with the sample size, plus a pass for
  two lines that contradict each other.
- **A published ranking is frozen.** Later fixes are switches that are off by default, in their own output files, and
  switches off must give the published result to the decimal. The live list only moves when ay says so: it is already public.
- **When a model changes, list every voiced line and graphic it breaks** and hand that over with the change.
- **After upload, sort the comments:** valid, partly valid, opinion, already handled. Test the valid ones as switches.
