# Design: The Vajra Keystone

One object, two readings. The rule for every part was that it had to work as a machine first, and that neither tradition could be a sticker on top of the other. If a shape could not honestly be read both ways, it was left out.

## Lore (as used in the film and README)

> Raised from beneath a temple that was never finished, and claimed by a monastery that was never mapped. Its builders called it the Keystone. Its keepers, the Thunderbolt. Both left the same warning: it does not open. It only shows that you were already inside.

## How the two traditions share each form

| Part | Latter-day Saint reading | Vajrayana reading | Why it is one form |
|---|---|---|---|
| Sun face, front wall | The sunstone capitals of the Nauvoo temple | Lotus mandala with a calm, half-closed gaze | Sun rays and lotus petals share one 20-fold ring |
| Beehive, second wall and the lift inside | Deseret beehive, with bees | Stupa: dome, square harmika with eyes, 13-step spire, moon and sun finial | A coiled skep and a stupa dome have the same silhouette |
| Four-gate palace, third wall | Compass and square, all-seeing eye | Mandala palace plan with four T-shaped gates | A palace plan is itself drawn with compass and square |
| Circle of sixteen figures, fourth wall | Prayer circle under a scalloped veil | Dharma wheel with eight vajra spokes and an endless knot hub | A ring of people becomes the rim of a wheel |
| Fold-out gates | Parted veil and trumpets on the temple | Torana gateway with dharma wheel and conches | One arch, one parted curtain |
| Oval stone at the centre | Seer stone | Wish-fulfilling jewel, the jewel in the lotus | A smooth stone that gives its own light |
| Two crystal lenses at the gimbal pivots | Urim and Thummim | Sun and moon discs | A pair of clear stones in silver bows |
| Four jointed prongs | Four corners, gathered to one point | Vajra prongs closing above the hub | They fold up from the corners, then curl until the tips meet |
| Keystones and frame | Keystone of the arch and of the faith | The sealing thunderbolt | Pressing it releases everything else |
| Floor | Four coloured quarters, ring of people | Sand mandala with vajra fence and flames | Court of a temple, court of a mandala |

**Scripts.** The ring gears carry "Holiness to the Lord" in the Deseret alphabet, in the wording used on the 1860 Deseret gold coin. They alternate with *Om Mani Padme Hum* in Tibetan script, which also runs all the way round the lid ring (30 times) and both sides of the outer gimbal ring (22 times). The closing emblem joins the two. All of it is shaped by a real text engine from Noto fonts, not drawn as pseudo-letters, and every vowel sign stays on its letter.

**Respect.** Everything used is public: temple exteriors, coins, stupas, published mandala plans and common mantras. No wording, signs, clothing or actions from Latter-day Saint temple ceremonies appear, no deity is shown, and nothing sacred is broken, burned or used as a threat. The unease comes from scale, dark and silence. The faces are calm and the object ends in light.

## The mechanism

Cube side is 2 units. Every item below is a separate object on its own pivot in the .blend file.

| Assembly | Parts | Motion |
|---|---|---|
| Keystones | 4 | Press in .042, spring click |
| Latches | 16, four per wall | Quarter turn, mirrored left and right |
| Ring gears | 5 (one per wall, one in the lid), 60 teeth | Neighbouring walls turn in opposite directions |
| Pinions | 20, 12 teeth each | Exactly 5 turns per ring turn, opposite direction, phase set so teeth fall into gaps |
| Medallions | 4 | The prayer-circle wheel counter-turns at half the ring rate |
| Walls | 4 hinged panels | Fall outward through 98.45 degrees in the order 3, 1, 2, 4, each with one small settle |
| Gimbal | Outer ring, inner ring, inner cube | Three nested axes at right angles (z, x, y), 2, 2.5 and 3 turns |
| Lift | 7 telescoping beehive tiers | Tiers are picked up one at a time by the one inside, total rise 1.122 |
| Iris | 8 blades in the crown | Each blade swings 66 degrees on its own pin |
| Lotus | 16 petals in two rings | Outer ring folds back 134 degrees, inner ring 103 degrees, rippling round the circle |
| Prongs | 4 arms, 3 segments each | Swing up 180 degrees from the corners, then curl 45 and 41 degrees until the tips meet |
| Inner cube | 8 octants on telescoping rods | Slide apart along the four diagonals |
| Gates | 4 | Rise out of the fallen walls until plumb |

Gears are true involute, module .024, 22.5-degree pressure angle. Pitch radii are .72 and .144, centre distance .864.

### Checked by the machine, not only by eye

- `scripts/bake.py` stops with an error if the camera, gimbal or hinges are not really animated.
- `scripts/clearance.py` tests moving parts against each other for overlap through the film. The only contacts left are pins inside their own hinges and pivots. It was run at coarse steps over the whole mechanism and at fine steps over the wall fall and the lotus and lift passage, not on every frame.

## Materials and light

Gold, silver and bronze with chamfered edges, reticulated pitting and conical brushing; dark red stained wood; oxblood lacquer; deep blue enamel. Warm gold key, deep red fill, cool silver rim, thin front strip. The world is black except for a dim painted studio that only the metals can see.

## Decisions worth knowing

- **Relief is real.** Ornament is drawn as vector shapes in Python and extruded with chamfers, so grazing light catches it. Only grain, pitting and brushing are textures.
- **The core is last.** The lens glimpsed under the crown and the closed inner cube hint at it, but it opens only after every other assembly has moved.
- **It is not one of the existing cubes.** The series already has a Buddhist one (The Bodhisattva's Reward) and a Masonic one (The Mason's Keystone). This one is a new object that sits between them.
