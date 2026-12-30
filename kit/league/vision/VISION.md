# How vision works in League: the 2014 season and today
Written 30 Dec 2026. **Say the year before you use a number: almost all of them have changed.** Sources: the League of Legends Wiki
(wiki.leagueoflegends.com), read as each page stood on 19 October 2014 (the day of the Worlds final, played on patch 4.14) and as it
stands now, Riot's tech post "A Story of Fog and War" (technology.riotgames.com/node/39) and our own test at the bottom.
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
| Lane minion | 1100 | 1200 (super minion 1350) |
| Turret | 1095, and shows invisible things in range | 1350, invisible things within 1100 |
| Normal ward | **1100**, invisible, 3 health | **900**, 3 health |
| Ward against wards | **Vision Ward, "pink"**: 100 gold, 1100 sight, true sight 1000, always visible, 5 hits, stays until killed, 1 on the map per player | **Control Ward**: 900, switches enemy wards off, 4 health, grows back, stays until killed, 1 per player |
| Yellow trinket | 60 seconds, 120 from level 9, one every 2 minutes; Greater Totem 3 minutes | 90 to 120 seconds, invisible after 2 seconds |
| Other wards | bought in the shop: 75 gold, 3 minutes. Sightstone (800 gold): 4 charges, 3 minutes each | from the support item: 150 seconds, invisible after 1 second. Farsight: 500 sight, stays, 1 health |
| How many | 3 invisible wards per player on the map | 3 per player, trinket and support item together |
| Red trinket | Sweeping Lens: 6 seconds, 400 radius (600 from level 9) | Oracle Lens: moves with you, 8 seconds since 26.01 |

**Only today, never in an old game:** plants (Scryer's Bloom lights a cone; plants came with patch 6.22, November 2016), Control Wards (same
patch), and **Faelights** (26.01, January 2026): fixed spots where a ward gets 25% more radius and lights an extra area for 45 seconds.

**Not sure:** in which patch normal wards went from 1100 to 900 and champions from 1200 to 1350. Patch 5.22 (November 2015) is the usual answer;
we didn't find it in the notes. A Worlds 2015 broadcast (before that patch) fits 1000 to 1100 best. So for 2016 look it up first.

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
Test: the minimap of a Worlds 2015 broadcast (SKT v KOO, final) shows wards and what is lit. Two areas, 12 wards, 2,258 minimap pixels of
walkable ground, each pixel 78 units.
| Rule | Right |
|---|---|
| Circle only, walls ignored | 85% |
| Circle, walls and brush, 1100 | **90% and 91%** |
| The same with 900 / 1000 / 1200 | 85 to 89% / 90% / 89% |

A ward icon covers its exact spot, so each ward could move by up to 4 pixels to fit, in the circle test as well. Most of what is left is the last
pixel at an edge, or ground lit by a champion or turret outside the test area. By eye the shapes are the same: corner by corner along the walls.
**So:** which corridor, camp or brush a ward lights is right if the ward's spot is right. A point within about 100 units of the edge is a coin flip:
don't build a claim on it. The brush rule itself couldn't be proven at this size (walls alone score the same).

## Placing real wards from a video, step by step
1. When and who: Riot's match timeline has every ward with player, type and second, **never the place**. Players' positions are there once a minute.
2. Where: get frames at those seconds (several uploads of one match have preview frames at different seconds), `frame_spot.py fit`, look at the
   overlay, then `spot` at the foot of the ward. Do it in two or more frames; they should agree within 200 units.
3. A later frame can prove it: the ward still stands there, or the enemy is standing on it to kill it at the second the timeline says.
4. What it saw: `ward_sight.py sees`. Move the ward by 150 units each way: does the answer hold?
5. Say how sure each one is. Two frames that agree: found. A faint bar in tiny frames: likely. No frame: only the timeline, so no place.
**A play that was really played is shown as footage first.** The map is for what footage can't show: everything the wards light at the same time.
