# Radial engine: research (2026-12-27)

## Facts stated in the video
1. **Four-stroke radials have an odd number of cylinders per row; with an even number an equally timed firing cycle
   is not feasible.** Wikipedia, Radial engine: "Four-stroke radials have an odd number of cylinders per row" and "If
   an even number of cylinders were used, an equally timed firing cycle would not be feasible."
   https://en.wikipedia.org/wiki/Radial_engine . Also Boldmethod (odd number, alternating firing order):
   https://boldmethod.com/learn-to-fly/aircraft-systems/radial-engine
   Hook "Five, seven, nine. Never eight": 5, 7 and 9 are the standard single-row counts (firing orders for all three
   in aircraftsystemstech, below). "Never eight" is true for four-stroke single-row radials (the claim the video is
   about); Wikipedia notes rare exceptions that are two-strokes (Zoche) or Nordberg diesels; the narration says
   "old radial airplane engine", and the key beat explains why an even four-stroke row can't fire evenly.
2. **Cylinders in a ring around one short crankshaft; all exposed to the airflow, cooled by air.** Wikipedia: "a
   single-bank radial permits all cylinders to be cooled equally"; Boldmethod: air-cooled radials need airflow over
   the cylinders. The R-2800 is described as "air-cooled radial".
3. **Single crank pin, one master rod, other rods pinned around its big end.** Wikipedia, Connecting rod: radial
   engines "typically use master-and-slave connecting rods"; "one piston ... has a master rod with a direct
   attachment to the crankshaft. The remaining pistons pin their connecting rods' attachments to rings around the
   edge of the master rod." https://en.wikipedia.org/wiki/Connecting_rod . Boldmethod: the first cylinder's rod is
   "the master rod"; the others connect to pivot points around it. (A single-row radial has a single-throw crank.)
4. **Four-stroke: each cylinder fires once every two turns.** Wikipedia, Radial engine: "the crankshaft takes two
   revolutions to complete the four strokes of each piston."
5. **Fires every other cylinder; 9-cylinder order 1-3-5-7-9-2-4-6-8.** aircraftsystemstech.com: "The firing order of
   a nine-cylinder radial engine is 1-3-5-7-9-2-4-6-8"; "all the odd-numbered cylinders fire in numerical
   succession". https://www.aircraftsystemstech.com/p/firingorder-firing-order-of-engine-is.html
   Wikipedia gives 1, 3, 5, 2, 4 for the five-cylinder.
6. **Skip-one works evenly only with an odd count (the maths, checked here).** Nine cylinders are 40 degrees apart;
   the crank pin passes them in order once per turn. Firing every other TDC gives 1,3,5,7,9 at 0, 80, 160, 240,
   320 degrees, then 2,4,6,8 at 400, 480, 560, 640: every gap 80 degrees = 720/9. With eight cylinders (45 degrees
   apart), 1,3,5,7 at 0, 90, 180, 270, then cylinder 1 would come round again; to fire 2,4,6,8 on the second turn
   they land at 405, 495, 585, 675 -> gaps 90, 90, 90, 135, 90, 90, 90, 45: uneven. Matches Wikipedia's statement in
   fact 1. The animation's crank angle is computed from these numbers.
7. **Bigger radials stack two odd rows; the Double Wasp has 18 cylinders.** Wikipedia, R-2800: "an American
   twin-row, 18-cylinder, air-cooled radial aircraft engine" (so 2 rows of 9). Wikipedia, Radial engine: extra rows
   increase capacity "without adding to its diameter".
   https://en.wikipedia.org/wiki/Pratt_%26_Whitney_R-2800_Double_Wasp

## Unsure / resolved
- "Link rods" vs "articulating rods" vs "slave rods": all names for the same parts; the narration uses "link rods",
  sources say slave/articulating rods pinned to the master rod's edge (knuckle pins). Fine.
- Which cylinder carries the master rod varies by engine; we put it on cylinder 1 (top), as in the Wikipedia
  animation.
- Link-rod pistons' strokes differ slightly from the master's in a real radial; our kinematics are the real
  articulated geometry, so this appears naturally (tiny).
- Hook aircraft is a generic vintage low-wing with an uncowled 9-cylinder radial, no markings or badges.

## Misconceptions avoided
- Not "odd for balance": the reason is the even firing interval with every-other firing in a four-stroke.
- The propeller/crank does not rotate the cylinders (that's a rotary engine, a different thing); ours is fixed.
