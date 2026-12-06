# Mazda 787B / R26B four-rotor: research

## Facts stated in the video (each with a source)
1. **The R26B has four rotors on one shaft, 654 cc each (2.6 L).** Mazda: "654cc x 4 rotors"; Wikipedia 787B: 2,616 cc four-rotor.
   - https://www.mazda.com/en/experience/mspr/motorsports/lemans/r26b/
   - https://en.wikipedia.org/wiki/Mazda_787B
2. **The rotor turns once for every three turns of the eccentric shaft, and each rotor gives one power pulse per shaft turn.** Wikipedia Wankel engine: "the rotor making one complete revolution for every three revolutions of the eccentric shaft"; "one power pulse is produced at each revolution of the shaft". (Also verified in the episode's geometry model: wankel.check() counts three top-dead-centre events per rotor turn.)
   - https://en.wikipedia.org/wiki/Wankel_engine
3. **Four rotors -> four pulses per shaft turn, the same as a V8.** Arithmetic from fact 2 (a four-stroke V8 fires 8 cylinders every 2 crank turns = 4 per turn). getcarsounds: "The four-rotor Mazda 787B ... fired four times per revolution, like a V8."
   - https://getcarsounds.com/engines/rotary/
4. **The exhaust has no valve; it is a port in the rotor housing wall, uncovered by the rotor tip in a sudden sweep, so each pulse is sharp (steep, rich in high harmonics) rather than a valve's gradual opening.** Wikipedia: "Valves and complex valvetrains are replaced by simple ports cut into the walls of the rotor housing"; Mazda rotaries before RENESIS used exhaust ports in the periphery ("The Renesis engine relocated the exhaust ports from the periphery of the rotary housing to the sides"). getcarsounds: "exhaust ports are peripheral ports in the housing wall, and the rotor's tip uncovers each one in a sudden sweep"; a poppet valve opens gradually; "Sharp pulses are rich in high harmonics, so the ear hears a buzzy, raspy, higher-pitched sound."
   - https://en.wikipedia.org/wiki/Wankel_engine
   - https://getcarsounds.com/engines/rotary/
   - Supporting: the R26B used peripheral porting (Wikipedia 787B "Peripheral porting"; Mulsanne's Corner: intake ports on the periphery of the rotor housings).
5. **Around 9,000 rpm; around 700 horsepower.** Mazda: 700 PS at 9,000 rpm. Sources differ on race trim (Evo: about 680 bhp at Le Mans with an 8,500 rpm limit; Mulsanne: 690 bhp at 9,000), so the script says "around" for both.
   - https://www.mazda.com/en/experience/mspr/motorsports/lemans/r26b/
   - https://www.evo.co.uk/mazda/206847/mazda-787b-the-anatomy-of-a-rotary-le-mans-icon
   - https://www.mulsannescorner.com/mazdar26b.html
6. **Six hundred pulses a second at nine thousand rpm.** 9,000 rpm / 60 = 150 shaft turns per second x 4 pulses per turn = 600.
7. **Variable intake trumpets: long for low-speed torque, short for high-speed power.** Mazda: the intake air horn extends or retracts; "a longer horn gives more low-speed torque, a shorter horn more high-speed power". Wikipedia 787B: telescopic runners, continuously variable for 1991.
   - https://www.mazda.com/en/experience/mspr/motorsports/lemans/r26b/
   - https://en.wikipedia.org/wiki/Mazda_787B
8. **Won the 1991 24 Hours of Le Mans; the only rotary-engined winner.** Wikipedia 787B (first Japanese manufacturer win, only non-reciprocating-engine winner); Evo ("remains the only rotary-engined winner").
   - https://en.wikipedia.org/wiki/Mazda_787B
   - https://www.evo.co.uk/mazda/206847/mazda-787b-the-anatomy-of-a-rotary-le-mans-icon
9. **"Everyone says it's the best sounding race car ever"** is framed as fans' opinion (hook), not a measured claim. No dB figure is stated.

## On screen only
- Three spark plugs per rotor (drawn in the port view): Mazda "three-plug system"; Wikipedia Wankel: "The Mazda R26B used three spark plugs per rotor".
- The car is a generic white prototype illustration (no livery, badges or text). No real footage, no recordings.
- The exhaust-pulse graph and the oscilloscope traces are labelled ILLUSTRATIVE; they show shape (sharp spike vs soft bump), not measured data.
- Rotor phasing in the stack (lobes 90 degrees apart) is drawn so the rotors take turns; the R26B's actual firing order is not stated.

## Unsure / resolved
- Exact race rpm/power: sources disagree (8,500-9,000 rpm; 630-700 hp) -> "around".
- Whether the R26B's exhaust ports are peripheral: not stated by Mazda's R26B page; all Mazda rotaries before RENESIS used peripheral exhaust ports (Wikipedia) and getcarsounds describes the 13B's peripheral exhaust ports. The narration only says "a port in the housing wall", which is true either way (side ports are also in a housing wall).
- "Rotaries banned": the 3.5 L formula outlawed Wankels from 1992 (Wikipedia; Jalopnik/SlashGear add nuance). Not stated in the narration.
- Common misconception avoided: the brap of a street-ported rotary at idle (overlap) is a different effect (SlashGear); this video is about the high-rpm shriek.
