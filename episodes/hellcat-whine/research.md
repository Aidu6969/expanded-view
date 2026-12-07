# Hellcat supercharger whine: research

## Facts stated in the video (each with a source)
1. **The Hellcat uses a twin-screw supercharger (IHI), about 2.4 litres.** EngineLabs: "a 2.4-liter twin-screw supercharger"; SlashGear: "All 6.2 HEMIs feature a twin-screw supercharger courtesy of IHI"; "The base Hellcat used a 2.4L model of the supercharger capable of 11.6 pounds of boost." (Some sources say 2.38 L; on screen we say 2.4 L.)
   - https://www.enginelabs.com/?p=8185
   - https://www.slashgear.com/1645827/hellcat-supercharger-type-fit-5-7-hemi
2. **Belt driven from the crankshaft, at 2.36 times crank speed ("about two and a third times faster").** EngineLabs: "The supercharger is driven 2.36:1 over the engine crank speed"; a decoupler on the supercharger drive pulley. SlashGear (twin-screw explained): "usually driven by a belt connected to the engine's crankshaft." 2.36 is about 2 1/3 (2.33).
   - https://www.enginelabs.com/?p=8185
   - https://www.enginelabs.com/?p=97954
   - https://www.slashgear.com/1575028/twin-screw-supercharger-explained/
3. **Two twisted (helical) screws, three lobes and five lobes, turning in opposite directions without touching.** EngineLabs: helical rotor pair, "3-lobe male, 5-lobe female"; SlashGear: "Two corkscrew-like 'rotors' spin in opposite directions"; Jalopnik: twin-screw rotors "fit together neatly, but, like roots blowers, do not make contact."
   - https://www.enginelabs.com/?p=97954
   - https://www.slashgear.com/1575028/twin-screw-supercharger-explained/
   - https://jalopnik.com/1933856/roots-supercharger-pros-cons/
4. **Air is trapped between the rotors and compressed inside the case (the pocket shrinks as it moves to the outlet).** SlashGear: "One of the rotors grabs incoming air from the throttle body and compresses it against the other rotor"; "The compressed air trapped between the rotors only has one path to escape, into the engine itself." Jalopnik: "roots blowers don't compress air inside their cases ... twin-screw superchargers do compress the air." Patent US4564345 describes air "compressed in trapped pockets" in screw-type rotors.
   - https://www.slashgear.com/1575028/twin-screw-supercharger-explained/
   - https://jalopnik.com/1933856/roots-supercharger-pros-cons/
   - https://patents.google.com/patent/US4564345
5. **The whine comes from the air leaving in bursts: each pocket opening to the outlet gives a pressure pulse; the pulses come so fast they are heard as a note, and the pitch rises with speed.** Low Offset: "As the rotors, or lobes, mesh together, they generate pressure waves and vibrations"; "These bursts of air release in quick succession, producing the high-pitched whine"; as the supercharger spins faster "the pitch of the whine increases". Patent US4564345: outlet air "rushes or backflows into the volumes as they become exposed to or merged into the outlet receiver chamber"; cyclic backflow is "a known major source of airborne noise".
   - https://low-offset.com/workshop/supercharger-whine
   - https://patents.google.com/patent/US4564345
6. **The fast screw turns at up to 24,000 rpm.** EngineLabs: "the low-speed rotor turning a maximum of 14,500 and the high-speed rotor spinning as high as 24,000 rpm." (Consistent with 3/5 lobes: 14,500 x 5/3 = 24,167.)
   - https://www.enginelabs.com/?p=8185
7. **Three puffs a turn, around 1,200 a second.** Arithmetic: the fast (male) rotor has three lobes, so three pockets are delivered per turn of it (= five per turn of the slow rotor; 14,500/60 x 5 = 1,208). 24,000 rpm / 60 = 400 turns per second x 3 = 1,200 per second. Said with "around".
8. **First Hellcat: up to 11.6 psi and 707 horsepower.** EngineLabs: "707 horsepower with 650 lb-ft peak torque"; "up to 11.6 psi of boost". Hagerty: "up to 11.6 psi of boost". (Later Hellcats were rated 717 hp, hence "the first Hellcat".)
   - https://www.enginelabs.com/?p=8185
   - https://www.hagerty.com/media/?p=298993
9. **"Everyone knows the Hellcat whine"** is a framing of fan culture (PopSci: "A supercharger has its own specific whine, especially inside muscle cars like a Dodge Challenger Hellcat"), not a measured claim.
   - https://www.popsci.com/technology/science-of-superchargers-engine

## On screen only
- Rotor cross-section: 3-lobe male, 5-lobe female; the female profile is generated in `rotors.py` as the region the male never sweeps (conjugate), so the drawn rotors cannot overlap. Male turns 5/3 as fast as the female, opposite direction. Profiles are illustrative, not IHI's real profile.
- The top-view pocket schematic and the pressure trace are labelled SIMPLIFIED / ILLUSTRATIVE (shape, not measured data).
- Car: generic two-door muscle coupe illustration, no badges, no lettering, no real footage. Sounds synthesized from the pulse model (whine at 3 x fast-rotor rpm / 60 Hz).

## Unsure / resolved
- 2.38 vs 2.4 L: both appear in press; we show "2.4 L" (EngineLabs, SlashGear).
- Timing gears and the drive also make noise (Low Offset mentions straight-cut gears). The narration says the whine is the air leaving in bursts, the primary source per Low Offset and the patent; gear noise is not claimed to be zero.
- Exact pulse count at redline depends on engine rpm; we state the fast rotor's maximum (24,000) and "around 1,200".
- Misconception avoided: not a whistle or a fan blade (centrifugal superchargers are a different design); a Roots blower moves air without internal compression (Jalopnik), so we don't call the Hellcat's unit a Roots.
