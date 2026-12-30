# How vision works in League: the 2014 season and today
Written 30 Dec 2026. **Say the year before you use a number: almost all of them have changed.** Sources: the League of Legends Wiki
(wiki.leagueoflegends.com), read as each page stood on 19 October 2014 (the day of the Worlds final, played on patch 4.14) and as it
stands now, Riot's tech post "A Story of Fog and War" (technology.riotgames.com/node/39), Riot's game files, and our own test further down.
Distances are game units, measured centre to centre. A map is about 14,000 to 15,000 units wide.

## The rules that never changed
- Sight is a circle around the thing that sees. **Walls always stop it.** There is no height: a ward doesn't see over a wall, whoever stands behind it.
- **Brush stops sight from outside, never from inside.** A ward in the open beside a brush sees nothing in it and nothing behind it. A ward
  inside a brush sees that whole patch and out of it on every side. That is why the good spots are brushes in a gap between two walls.
- Everything of your team shares sight: champions, minions, turrets, wards, pets.
- True sight (seeing invisible things) needs normal sight too: it doesn't go through walls either.
- The fog in the game is worked out on a coarse grid of 128 by 128 over the map (about 115 units a square) and then blurred. So even the
  game's own edge of a lit area is soft. Never draw it as a hard one unit line and call it exact.

## The numbers
| | 2014 season (Worlds final) | Today (Dec 2026) |
|---|---|---|
| Champion sees | 1200 | 1350 |
| Lane minion | 1200 (Riot's 4.20 file; the wiki said 1100) | 1200 (super minion 1350) |
| Turret | 1095, and shows invisible things in range | 1350, invisible things within 1100 |
| Bought ward, Sightstone ward | **1100**, invisible, 3 health | the ward from the support item: **900**, 3 health |
| Ward against wards | **Vision Ward, "pink"**: 100 gold, 1100 sight, true sight 1000, always visible, 5 hits, stays until killed, 1 on the map per player | **Control Ward**: 900, switches enemy wards off, 4 health, grows back, stays until killed, 1 per player |
| Yellow trinket ward | **900, not 1100**, invisible, 3 health; 60 seconds, 120 from level 9, one every 2 minutes; Greater Totem 3 minutes | **900**, 90 to 120 seconds, invisible after 2 seconds |
| Other wards | bought in the shop: 75 gold, 3 minutes. Sightstone (800 gold): 4 charges, 3 minutes each | from the support item: 150 seconds, invisible after 1 second. Farsight: 500 sight, stays, 1 health |
| How many | 3 invisible wards per player on the map | 3 per player, trinket and support item together |
| Red trinket | Sweeping Lens: 6 seconds, 400 radius (600 from level 9) | Oracle Lens: moves with you, 8 seconds since 26.01 |

**Only today, never in an old game:** plants (Scryer's Bloom lights a cone; plants came with patch 6.22, November 2016), Control Wards (same
patch), and **Faelights** (26.01, January 2026): fixed spots where a ward gets 25% more radius and lights an extra area for 45 seconds.

**Not sure:** in which patch normal wards went from 1100 to 900 and champions from 1200 to 1350. Patch 5.22 (November 2015) is the usual answer;
we didn't find it in the notes. A Worlds 2015 broadcast (before that patch) fits 1000 to 1100 best. So for 2016 look it up first.
**Trinket or bought?** Riot's timeline says it for every ward: `SIGHT_WARD` is bought or Sightstone (1100), `YELLOW_TRINKET` is the free one (900).
Read it before you draw a 2014 ward. The two ranges come from Riot's own game files of that time (LeagueSandbox's 4.20 data for the trinket, the
original `SightWard.lua` script for the bought one).

## What a ward is really for (use this before calling one good)
1. Which way in or out does it light? One ward in the brush of a gap can cover both sides of a wall.
2. What does the team do with it? Seeing the enemy jungler on one side means the other side is safe to attack for the next seconds.
3. How long does it still stand? A 2014 trinket ward was gone after a minute.
4. Did the enemy know? A pink ward can be seen; an invisible one can't, unless they walked past at the right time.

## The tools here
| Tool | What for |
|---|---|
| `ward_sight.py` | what any spot sees, on the game's own map file: a picture, or yes/no with the wall that is in the way |
| `frame_spot.py` | a gameplay frame in, the place on the map out: how to find out where a ward in a clip really stands |
| `rift3d.py` | the same map in 3D with fog, as a still for a video (`example-2014-final.json`) |

`python ward_sight.py setup` fetches the two map files (Riot's, so they're not in this repo) from the public LeagueSandbox copy.
**2014 = the old Rift, for games up to patch 4.19. 2015 = the rebuilt one as it came out in 4.20.** Today's map isn't there: walls, brush and
objects have changed since. For today's map take the navigation file from an installed game first; don't draw today's wards on these two.

## How exact is it? Tested, not guessed
Seven real pictures from the game, each laid over our map file with the game's own camera. "Right" = the share of 50 unit squares of walkable
ground where the game and we agree on lit or dark, at the range in the table. "Circle" is the same with walls and brush ignored.
| Real picture | Source of the light | Right | Circle |
|---|---|---|---|
| 2014 map, brush under red buff (a ward guide's still) | one spot with wards, 900 fits best | **93%** (87% at 1100) | 85% |
| 2014 map, top lane | one champion, 1200 | **93%** | 90% |
| 2014 map, mid lane | one champion, 1200 | 90% | 85% |
| River brush, 2021 | one ward, 900 | **94%** | 89% |
| 4.20 map, dragon (Rift Scuttler's light) | range not known, 1250 fits best | 93% | 95% |
| 4.20 map, Baron (same) | range not known, 1200 fits best | 90% | 88% |
| Worlds 2015 final, minimap, 12 wards | bought wards, 1100 | 90% and 91% (85 to 89% at 900) | 85% |

**What that proves.** The shape: which side of a wall, which corridor, which brush is lit. In the top lane shot the ground in the brushes stays dark
from outside; in the river shot a ward in the brush sees out on both sides. At dragon there is little wall in the way, so a circle does as well.
**What it doesn't.** The last 50 to 100 units at an edge: a point there is a coin flip, don't build a claim on it. That a bought ward reached
exactly 1100: the pictures fit 1000 to 1100 (two stills of a 2013 guide fit a bit less), the number itself is from Riot's script.
In the guide's stills the ward could move by up to 150 units to fit, and the kind of ward isn't said.

**The edge is soft in the game.** Measured: full light until about 100 units before the end, half at about the range (minus 50 to plus 50), dark about
100 to 150 units further. So a picture for a video blurs our sharp edge by 60 units: `ward_sight.py show` and `rift3d.py` do it by themselves (`--sharp` and
`"edge": 0` switch it off). A hard line would claim more than anyone knows.

**A second tool agrees.** github.com/aGautrain/shadow-of-legends (playable at agautrain.github.io/shadow-of-legends) is somebody else's ward simulator for
today's map, made from Riot's map file as well. It uses the same rules: circle, walls block, brush blocks from outside, a ward in a brush sees that
whole patch and out of it. Good for a quick look at today's map, which our two files are too old for.

**Where to find such pictures:** the wiki's own files (`ScuttleCrabVisionDragon.png`, `Fog_of_War_no_ward.png` with `Ward_revealing_Fog_of_War.png`,
`Old_vs_New_Fog_of_War.gif`) and old ward guides on YouTube (VMoXybmThNI, GfG4S4TXQc8). Every YouTube video has three automatic stills in full size:
`https://i.ytimg.com/vi/<id>/maxres1.jpg`, `maxres2.jpg`, `maxres3.jpg`. They open from the cloud without a download. Never put them in this repo.

## Placing real wards from a video, step by step
1. When and who: Riot's match timeline has every ward with player, type and second, **never the place**. Players' positions are there once a minute.
2. Where: get frames at those seconds (several uploads of one match have preview frames at different seconds), `frame_spot.py fit`, look at the
   overlay, then `spot` at the foot of the ward. Do it in two or more frames; they should agree within 200 units.
3. A later frame can prove it: the ward still stands there, or the enemy is standing on it to kill it at the second the timeline says.
4. What it saw: `ward_sight.py sees`. Move the ward by 150 units each way: does the answer hold?
5. Say how sure each one is. Two frames that agree: found. A faint bar in tiny frames: likely. No frame: only the timeline, so no place.
**A play that was really played is shown as footage first.** The map is for what footage can't show: everything the wards light at the same time.
