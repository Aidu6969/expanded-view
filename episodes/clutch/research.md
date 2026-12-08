# How a clutch actually works: research

Researched 2026-12-08. Every claim in the narration maps to a fact below.

## Facts stated in the video
1. **Flywheel bolted to the crankshaft, turns whenever the engine turns; its face is a friction surface.**
   Haynes, "Anatomy of your car's clutch": https://us.haynes.com/blogs/tips-tutorials/anatomy-your-cars-clutch
2. **Clutch disc has friction material on both sides (one against the flywheel, one against the pressure plate)
   and its centre is splined to the gearbox input shaft.** Haynes (same page): "The splines at the centre of the
   clutch plate mate with the splines on the end of the input shaft." Schaeffler/LuK Clutch Course §1.3, §4.1
   (linings riveted to the disc, disc clamped between flywheel and pressure plate):
   https://media-aftermarket.schaeffler.com/_storage/asset/248459/storage/master
3. **Pressure plate is bolted to the flywheel and is a spring-loaded clamp; the diaphragm spring generates the clamp
   load.** Haynes; LuK Clutch Course §1.3 ("The diaphragm spring generates the clamp load and forms the lever between
   release bearing and pressure plate").
4. **Pedal up = engaged: the spring clamps the disc between plate and flywheel, so engine and gearbox input turn at the
   same speed.** x-engineer.org, "How a clutch works":
   https://x-engineer.org/automotive-engineering/drivetrain/coupling-devices/how-a-clutch-works/ ; Haynes ("With the
   clutch engaged, the input shaft turns at flywheel speed").
5. **Pressing the pedal: the release fork pushes the release bearing into the diaphragm spring fingers** (Haynes);
   in a push-type clutch "the release bearing pushes onto the diaphragm spring fingers" and the pressure plate is
   lifted off by tangential leaf springs (LuK §2.3.1).
6. **The spring is a lever pivoting on support rings: ~8 mm release travel gives ~2 mm lift, a 4:1 ratio** (LuK §2.2,
   "8 mm of release travel corresponds to 2 mm of lift, i.e. to a transmission ratio of 4:1"). Narration says
   "only about two millimeters" (hedged; exact lift varies by clutch).
7. **Disengaged: the disc separates and the input shaft no longer has to turn with the flywheel** (Haynes, x-engineer).
8. **Slip = speed difference between flywheel and disc/input shaft; slip produces heat, which is what wears the disc**
   (x-engineer: "The clutch slip is the speed difference..."; heat from slip drives disc wear). The bite point is the
   pedal position where the disc starts to transmit torque while still slipping (common usage; the cushion segments
   in the disc make this engagement gradual: LuK §2.2).
9. **Clutch is engaged by default with the pedal up** (Haynes: "engaged when the pedal is up and disengaged when it is
   down"): basis of the punchline "the spring holds on, your foot lets go".

## Visual simplifications (stated on screen / in description)
- Half cross-section, motion exaggerated (×3) so a 2 mm lift is visible; the 4:1 lever ratio is kept in the model.
- Damper springs drawn on the disc hub (Haynes: torsional damper springs on the hub) but not discussed.
- Pedal-to-bearing linkage (hydraulic or cable) not shown in detail; only "release bearing" is named.
- Speeds in the dials are illustrative, labelled as such.

## Misconceptions avoided
- Not "the pedal pushes the clutch together": it is the opposite; the spring clamps, the pedal releases.
- Did not state a clamp-load number: sources give no passenger-car figure (LuK's 27,000 N example is a large
  truck-size lining), so none is stated.
- Pull-type clutches exist (bearing pulls the fingers); the video shows the common push type and says "presses".
