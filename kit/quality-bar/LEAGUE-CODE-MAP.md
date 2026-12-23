# League GOAT video: which code draws which graph

The build that runs is `quality-bar/league-build/` in the project's shared folder (private: faces, logos and the final voice
timing; it comes from the handoff pack's `next-refs-delta-12*` zips). Read its `RUN.md` and open its `GALLERY.jpg`. The same code
without those files is on repo branch `claude/project-thread-0s8qzs`, folder `projects/lol-second-goat/video/`, for reading
only: it stops at `Cannot find module './vo-timing.json'`.

The whole cut is `src/draft/Draft.tsx` (component `Draft`): one timeline of every line and what it shows. Take the
machinery from it (timing, camera, rings, labels), not the scenes: a new video doesn't show League's set pieces, titles or look again
(RECIPE.md step 0). Each new graph is built next to its own pro reference frame (RECIPE.md step 2).

| File (`src/draft/` unless noted) | Components | What it is in the League video |
|---|---|---|
| Draft.tsx | Draft | the full timeline: lines, clips, graphs, music |
| Polish.tsx | Roadmap, SectionOpener, PartTop, RankedElo, EloTowers, CoinRow, LongRec, AxisSweep, StatSheet, TaggedClips, MatchupSheet, WeightFaders | roadmap card; word card over blurred clips then clips (section openers); "#1 IN ..." winners boards; Elo; ten coins; longevity + recognition; axis arrows on "going right" |
| Fixes1127.tsx, Fixes1127b.tsx | StatRadar, SpiderSix, EloSteal, EloLine, LongRace, MissingYears, StatMeanings | spider diagrams side by side; the Elo tug-of-war split bar; longevity as time; Faker's missing early games |
| Graphics.tsx | PyramidTwist, TwoFakers, MonteCarlo, MonteCarloIntro, PlayerCards, DreamSeasons | the photo pyramid and its swaps; two Fakers; Monte Carlo page and dice graph; player cards |
| Bars.tsx | HardestRuns, WorldsValues, PriceClimb, HardestBars | what each trophy is worth; the hardest Worlds runs with team logos |
| Averaged.tsx | TrophyWeight, AveragedCups, HardRunBonus, AbsoluteCinema, ChatLine | trophy weight bar; the cinema meme; chat lines |
| Boards.tsx | Face, WithWithout, AllProTest, SideBars, SideScale, SideCoins, SideTowers, MLBoard | photo ring helper; "if Chovy leaves"; All-Pro hemicycle seats; MachineLoLing-style boards |
| PMLedger.tsx, TeamRoles.tsx | PMLedger, TeamRoles | plus-minus running ledger; win shares per player (IG 2018) |
| LeadBars.tsx | LeadBars | "where Knight's lead comes from" diverging bars |
| Silverware.tsx | Silverware | "what it takes to reach Faker" trophies panel |
| SeasonList.tsx, Lists.tsx, PillBars | SeasonList, StackedLines, PillBars, TitleList | best statistical seasons; big-stage lists |
| TitleShare.tsx, TrophyShare.tsx, TrophySplit.tsx | | share of a title; trophy share bar |
| KillsLine.tsx, Slope.tsx, HeadToHead.tsx, PercentStack.tsx, VersionOne.tsx | | LPL vs LCK kills line; fans vs model slope; head to head; % stack; "version 1" bars |
| Overlays.tsx | NameTag, TextRing, BigWord, ChapterTitle, ArticlePage, Quote, CommentPile, FlipCounter, TypedNumber | name tags, the circular text ring round a clip, chapter titles, article pages with a highlighted line, real fan comments |
| Clip.tsx | Clip, RingClip, SplitClips, Cuts | footage: clips, a clip inside a ring, split screens |
| Banners.tsx | StatBanner, RecordCounter, QuoteSubtitle | stat banners over footage |
| Music.tsx | Music | the music beds, drops and the boss track |
| OutroCard.tsx | OutroCard | outro card with the publisher line |
| `src/lib/ui.tsx` | ease, pop, Photo, Frame, Count | shared easing, photo and count-up helpers |
| `src/scenes/` | LineChart, HBars, Scatter, RankShift, FaceWall, Top5 | the early sample scenes |

Renders: per-scene cache (`psych-video/tools/scene_render.mjs` or the kit `edit-engine/`), only changed scenes render,
sound in one pass. Fonts in `public/fonts/` are SIL OFL (Anton, Bebas Neue, Inter).
