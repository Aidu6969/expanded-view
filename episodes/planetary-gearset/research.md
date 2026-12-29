# How planetary gears actually work: research

Researched 2026-12-29. Every claim in the narration maps to a fact below.

## Facts stated in the video
1. **In a planetary automatic no gear slides and nothing unmeshes: the gears stay in constant mesh; clutches and bands
   hold or release members instead.** Studebaker tech page "Planetary gears": the gears stay in constant mesh, so "gear
   changes are made without engaging or disengaging gears," unlike a manual; clutches and bands hold or release members
   to set the ratio and direction. https://studebaker-info.org/Tech/Txplanet.html
2. **A typical (conventional, torque-converter) automatic gets every ratio, reverse included, from planetary
   gearsets.** Wikipedia "Epicyclic gearing": band brakes hold and release the carrier, sun or ring to give the speed
   ratios, and with stages in series "This is the way most automatic transmissions work."
   https://en.wikipedia.org/wiki/Epicyclic_gearing . Wikipedia "Ravigneaux planetary gearset": the set "provides three
   or four forward gear ratios and reverse by braking or restraining various elements".
   https://en.wikipedia.org/wiki/Ravigneaux_planetary_gearset . Wording kept to "a typical automatic" because CVTs and
   dual-clutch gearboxes do not work this way.
3. **Parts: sun gear in the middle, planet gears around it held by a carrier, ring gear with internal (inward) teeth.**
   Wikipedia "Epicyclic gearing" (sun = central gear, carrier holds the planets, ring gear "has inward-facing teeth");
   YourMechanic: "sun gear, planet gears, planet gears' carrier, and the ring gear."
   https://www.YourMechanic.com/article/how-an-automatic-transmission-works
4. **The rule: drive one member, hold one, the third is the output.** freeasestudyguides (ASE study guide): "A clutch
   drives an input member, while a band or one-way clutch holds another member in reaction. This action causes the
   third member to output the desired gear mode and ratio." https://freeasestudyguides.com/planetary-gearset-direct.html
5. **Hold the ring, drive the sun: the carrier turns slower than the sun (gear reduction), same direction; it is the
   lowest ratio one simple set can give, so torque is multiplied.** 1971 Chevrolet transmission manual: hold the
   internal gear and drive the sun, the "planet carrier turns slower than sun gear-thus providing gear reduction."
   https://oldcarmanualproject.com/manuals/trans/TTransChev1971/TTransChev197124.html . Wikipedia: ring held, sun in,
   carrier out is "the lowest gear ratio attainable with an epicyclic gear train." woodgears.ca: carrier turns
   S/(R+S) per sun turn. https://woodgears.ca/gear/planetary.html . With our 30/66 teeth that is 1 : 3.2 (torque about
   3.2 x, minus small losses); the video shows speed tiles, not a torque number.
6. **Hold the carrier: the planets can't travel, they spin in place as idlers, and the ring turns the other way:
   reverse.** 1971 Chevrolet manual: hold the planet carrier and drive the sun; the pinions act only as idlers and the
   internal gear turns in the opposite direction. freeasestudyguides: "Holding the carrier in reaction causes the
   pinions to act as idlers, resulting in reverse gear." The Ravigneaux reverse in Wikipedia's table also brakes the
   carrier. Ring speed = -S/R x sun = -0.45 x with our teeth (shown as -45%).
7. **Lock any two members together and the whole set turns as one unit: direct drive, 1:1.** 1971 Chevrolet manual:
   lock any two members together and the whole train turns as one unit. freeasestudyguides: "Driving two members with
   no member held in reaction results in a direct 1:1 gear ratio."
8. **Clutches and bands choose which part is held / driven.** Studebaker page (fact 1); freeasestudyguides (fact 4);
   Ravigneaux article (Ford FMX: two clutches and two band brakes, hydraulically operated).

## Kinematics used in the animation (scene.py)
- Teeth: sun S = 30, planets P = 18, ring R = 66. R = S + 2P (woodgears.ca: "R = 2 x P + S"). Three equally spaced
  planets need (S + R)/3 to be a whole number: 96/3 = 32, OK. Module 10 px: pitch radii 150 / 90 / 330 px.
- Speed relation (Willis): S*ws + R*wr = (S + R)*wc. Planet spin relative to the carrier: S*(ws - wc) = -P*phi',
  R*(wr - wc) = P*phi'. Gear angles are integrated from these, with tooth phases set so every mesh interlocks.
  Low: wr = 0 -> wc = 30/96 ws = 0.31 ws. Reverse: wc = 0 -> wr = -30/66 ws = -0.45 ws. Direct: all = ws.

## Unsure / resolved
- "Not one gear slides": true for the planetary gear train itself; a manual's synchro sleeves slide, an automatic's
  members are held by clutches/bands (fact 1). Parking pawl not mentioned.
- Real automatics use compound sets (Simpson, Ravigneaux, Lepelletier); the video shows one simple set and says so in
  the description ("simplified single gearset"). Real reverse in many boxes comes from a compound set, but the
  carrier-held principle is the textbook one (facts 6) and is the Ravigneaux reverse.
- Overdrive (carrier driven) is not mentioned, to keep the beat count.

## Misconceptions avoided
- Not "the gears shift": nothing moves along a shaft; only which member is held changes.
- The carrier in low turns the SAME way as the sun (slower), the ring in reverse turns OPPOSITE.
