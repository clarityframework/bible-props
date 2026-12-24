# 2. Town wall and gate  (`towngate.py`)

**What it is.** The gate of a fortified town with a piece of the wall on both sides (4 to 8 m each; we repeat the wall ourselves). Seen from outside at eye height with people in front, from inside the passage, and from far away. In the ancient Near East the gate is also the market, the court and the place where the elders sit: there are benches and rooms in it.

## Measures we found (all read on 24 December 2026)
| what | measures | source |
|---|---|---|
| Arched gate of mud brick, Tel Dan, Middle Bronze Age | about 15 m wide in all, 13.5 deep, 6 to 7 high; two towers with a face of about 5 m; the arch set back 1.7 m between them; arch span 2.4 m; 17 courses of brick above it | library.biblicalarchaeology.org (picture bsba070502620) ; madainproject.com/abrahams_gate |
| Gate with rooms, Megiddo, Iron Age | 14.6 m wide, 10.2 deep; passage 4.2 m; rooms 2.8 x 2.2 m; walls 1.6 m | armstronginstitute.org/810, after Milson 1986 and E. Mazar 2011. That article argues for an early date; the date is disputed, the measures are what we want |
| Same passage and walls at Hazor and Gezer | 4.2 m and 1.6 m | the same |
| Gate at Lachish, Iron Age | inner gate about 25 x 24.5 m, three rooms on each side; town wall over 4 m thick; towers over 6 m wide; mud brick on a stone foot; kept to 4 m high | madainproject.com/tel_lachish_gate |
| Outer walls of Babylon, 6th c. BC | a wall of mud brick 7 m, a wall of burnt brick 7.8 m, about 12 m between; towers 8.4 m wide; bricks 33 x 33 and 32 x 32 cm | R. Koldewey, The Excavations at Babylon, 1914, pp. 1 to 4 (public domain, Project Gutenberg 71398) |
| Ishtar Gate, Babylon | the gate about 15 m high; the front in Berlin 14 m high and 30 wide; blue glazed brick, bulls and dragons in low relief in white and yellow; doors of cedar with bronze | en.wikipedia.org/wiki/Ishtar_Gate, after Podany 2018, National Geographic 2018 and the king's own inscription |
| Doors of Balawat, Assyria, 9th c. BC | two leaves about 6.8 m high, eight bands of bronze across each; they turn on round posts in stone sockets, not on hinges | en.wikipedia.org/wiki/Balawat_Gates |
| Jerusalem before AD 70 | wall 10 cubits thick, 20 high, with battlements of 2 and turrets of 3 cubits: 25 in all; towers 20 x 20 cubits | Josephus, War 5.153 to 5.157, lexundria.com. An ancient writer's numbers, and he likes them large |
| Roman gate under the Damascus Gate, Jerusalem | three arched openings between two towers; the east tower still stands 12 m high; large dressed stones with a drawn margin | jewishvirtuallibrary.org, Northern Gate of Aelia Capitolina |
| Porta Nigra, Trier | 36 m long, 21.5 deep, 29.3 high; two openings of 14 feet (4.3 m) | structurae.net ; Smith's Dictionary, "Porta", penelope.uchicago.edu |
| How a gate was shut | a wooden bar across the inside, held by an iron pin dropped through it | Smith's Dictionary, "Porta" |

One cubit = .45 m, written once.
**Not found by us:** the size of stones in Iron Age gate walls, thickness of door leaves, the size of mud bricks in Judah, width of the three Roman openings in Jerusalem. Look them up or write "ours".

## What must differ
| `period` | what makes it that one |
|---|---|
| `bronze` | mud brick, plastered; round arch of brick between two towers |
| `iron` | rough field stones at the foot, mud brick above, plaster that has fallen in places, a wooden lintel and NO arch; rooms on both sides of the passage, stone benches |
| `babylon` | baked brick 33 cm square, straight sharp courses, round arch, stepped battlements; `glazed` for the blue front |
| `herod` | very large limestone blocks, laid dry, each with a flat margin of 8 to 10 cm round a slightly raised face |
| `rome` | cut stone, one large arch for carts and one or two small for people, half columns or flat pillars |
| `medieval` | smaller stones in mortar, pointed or round arch, slits, battlements |

## Knobs
`period`, `passage` (width of the opening), `height` (of the wall), `towers` (0 or 2), `thick` (of the wall), `rooms` (0, 1, 2 or 3 a side), `wing` (length of wall on each side), `doors` (None, 'open', 'half', 'shut'), `battlements` (True or False), `glazed`, `age` (0 new, 1 old and mended, never a ruin unless `ruin=True`), `seed`. Colours through STUFF.

## What it hands back
`form(**knobs) -> (parts, joints)` with `BIG=8.`. Roles: `foot` (stone), `wall`, `quoin`, `arch`, `lintel`, `door`, `band`, `socket`, `bar`, `bench`, `plaster`, `road`. The opening is centred on x=0, outside is +y, the road is z=0. Also `way(**knobs)`: the free box a person can walk through, in metres, so that people can be placed.

## What stops it
- It STANDS: courses are bonded (no joint above a joint), the arch has a wedge at the top and real wedges round it, a lintel lies at least 25 cm on each side, a wall carries itself.
- Nothing passes through anything: a door leaf turns in its socket without cutting wall or road, at every angle from shut to open.
- Every stone and brick has depth and its own size within its course. Joints are gaps, not lines. Large stones are not all alike, and not one of them is a perfect box.
- It stands on the ground everywhere: no slit of light under it, foundation stones a little sunk.
- Not concrete: that is what people said of our own first stone walls. The cause was one colour, one roughness and no visible joints.
- At most 10 minutes to build and 40 MB. If single stones cost too much, make the visible face of stones (20 to 40 cm deep) in front of one solid core, and say so.
- No light, shadow or streaks painted into the form.
- No letters, unless you can give source and reading. No modern flags, ropes or signs.
