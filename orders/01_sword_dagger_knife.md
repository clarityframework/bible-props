# 1. Sword, dagger, knife  (`sword.py`)

**What it is.** One file that gives any blade a person of the ancient or medieval world carried: from a small household knife to a medieval sword. Seen lying on a table or on the ground, hanging at a belt, standing in a corner, in a hand. Never in use on a person, never with blood.

## Measures we found (all read on 24 December 2026)
| what | measures | source |
|---|---|---|
| Sickle sword, Assyria, about 1307 to 1275 BC, bronze | 53.5 cm long, 7.2 wide over the curve, 1.2 thick | Metropolitan Museum, object 322443, metmuseum.org/art/collection/search/322443 |
| Sickle swords in general, Bronze Age, western Asia and Egypt, out of use about 1300 BC | usually 50 to 60 cm; only the OUTSIDE of the curve is sharp | en.wikipedia.org/wiki/Khopesh |
| Iron sword from Vered Jericho, late 7th c. BC | about 1 m (one text says a metre, another three feet); iron blade, bronze haft, remains of a wooden grip | cojs.org/iron_sword-_7th_century_bce ; Ensign, June 1987, p. 57 |
| Ehud's dagger | "two edges, a cubit in length" (a rare word for the measure; take .45 m, one number in one place) | Judges 3:16 |
| Roman sword of the Republic (Hispaniensis) | blade 60 to 70 cm, 4 to 5 wide, slightly waisted | acoup.blog, 5 Jan 2024, after Horvat and Connolly |
| Roman, Mainz type, about AD 1 to 50 | blade 40 to 55 cm, 5.5 to 7.5 wide, tapering, long point | the same, after Bishop and Coulston pp. 78 to 81 |
| Roman, Pompeii type, later 1st and 2nd c. | blade 42 to 50 cm, 4.2 to 5.5 wide, edges PARALLEL, short point | the same |
| Four Roman swords from a cave by the Dead Sea, about AD 130 | iron blades 60 to 65 cm (three), 45 cm with a ring pommel (one); three still in scabbards of wood and leather | livescience.com, report on the Cave of Swords |
| Bone grip of a Roman sword, AD 50 to 70 | 86 mm long, 27 x 13 mm | London Museum, object 26380 |
| Bone grip of a Roman sword, Caerleon | 87 mm long, hole for the tang 12 to 17 mm | Museum Wales |
| Roman dagger (pugio) from Usk, mid 1st c. | 335 mm in all, handle 105, guard 57 wide, blade under 40 wide, sheath about 220 x 55 | Museum Wales, "Roman iron dagger with inlaid scabbard" |
| Small Roman knives | 82 mm in all, bone handle 39, blade 15 wide ; 94 mm | London Museum, object 19311 ; Museum Wales 77.40H/3.40 |
| Hand-and-a-half sword, 1250 to 1350 | 115 cm, 1.4 kg, blade 89.5, 4.9 wide at the hilt, round pommel 6 across, cross 30.5 | Fitzwilliam Museum, HEN.M.188-1933 |
| One-handed medieval swords, type XII | blades 30 to 36 inches (76 to 91 cm) | myarmoury.com/feature_spotxii.php |

**Not found by us:** thickness of the Roman and Iron Age blades, a larger kitchen or butcher's knife of the Iron Age, a knife of Judea in the 1st century. Look them up, or write "ours" (we would start at 4 to 6 mm at the spine).

## What must differ
| `period` | when and where | what makes it that one |
|---|---|---|
| `sickle` | Canaan, Assyria, Egypt, to 1300 BC | cast in one piece of bronze, blade and handle; straight neck, then the curve; edge on the outside; handle filled at the sides with wood |
| `iron` | Israel, Judah, Assyria, 1000 to 586 BC | long straight iron blade, two edges, midrib low or none, wooden grip on a tang, bronze at the hilt |
| `hispaniensis`, `mainz`, `pompeii` | Rome, 200 BC to AD 150 | three different outlines, see above; grip of bone with four ridges for the fingers, guard and round pommel of wood |
| `spatha` | Rome, from the 2nd c. | long, parallel, for a rider; ring pommel possible |
| `dagger` | `iron` or `rome` in `land` | the Roman one is waisted like a leaf, two plates on the handle held by rivets, a round swelling in the middle of the handle |
| `knife` | household, any time | ONE edge, back straight or curved, handle of wood or bone |
| `medieval` | Europe, 1000 to 1350 | straight cross, long shallow groove down the blade, disc or brazil-nut pommel, grip of wood under leather |

## Knobs
`period`, `length` (whole length, None = the usual one of its period), `width`, `edge` (1 or 2), `grip` ('wood', 'bone', 'bronze', 'leather'), `rich` (0 a soldier's, 1 a king's: gold leaf at the hilt, never on the blade), `scabbard` (None, 'on', 'beside'), `belt` (True adds straps and rings), `pose` ('lying', 'standing' against nothing: the point on the ground, upright), `seed`. Wear is `--wear` in look.py (0 to 1) and goes through `base.make`.

## What it hands back
`form(**knobs) -> (parts, joints)`. Roles: `blade`, `guard`, `grip`, `pommel`, `rivet`, `scabbard`, `fitting` (metal of the scabbard), `belt`. Length along x, point to +x. Also one small function `hold(**knobs)` that gives the middle of the grip and its direction in metres, so that a hand can be put there.

## What stops it
- Nothing passes through anything: the blade lies INSIDE the scabbard with a gap, the tang inside the grip, rivets in holes.
- The blade has thickness: a section with a midrib, flat or groove, ground to an edge that is 0.3 to 0.6 mm thick and not zero. The grinding runs evenly to the point.
- Lying, it touches the ground where a real one would (pommel or guard, and the blade near the point) and is therefore a little tilted. It does not float, and does not lie flat like a drawing.
- Metal is not a mirror. Iron that is used is grey, with darker rust in the pits and brightness only along the edge.
- No light, shadow, shine or rust painted into the form.
- No letters or signs on it, unless you can give the source and the reading.
