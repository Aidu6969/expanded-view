# Dual-clutch transmission (DCT / DSG / PDK): research

Facts the video states, each with a source.

1. **A DCT upshift takes about the time of a blink.** Published dual-clutch shift times: McLaren 675LT SSG 40 ms,
   Shelby GT500 (Tremec TR-9070) 80 ms, Bugatti Veyron DSG 100 ms, AMG SpeedShift as little as 100 ms, Nissan GT-R
   150 ms. A single blink lasts about 0.1 to 0.4 s.
   - https://en.wikipedia.org/wiki/Shift_time
   - https://bionumbers.hms.harvard.edu/bionumber.aspx?id=100706
   - Note: the often-quoted "DSG shifts in 8 milliseconds" is unproven and not a manufacturer claim
     (https://en.wikipedia.org/wiki/Direct-shift_gearbox). **Not used.** We say "about the time it takes to blink".
2. **A manual interrupts power during every shift.** Pressing the clutch "disconnects the engine from the gearbox and
   interrupts power flow" (torque interrupt / shift shock).
   - https://www.howstuffworks.com/dual-clutch-transmission.htm
3. **Two gearboxes in one: odd gears on one clutch, even gears on the other.** First, third, fifth (and reverse) on one
   clutch; second, fourth, sixth on the other.
   - https://www.howstuffworks.com/dual-clutch-transmission.htm
   - https://en.wikipedia.org/wiki/Dual-clutch_transmission
4. **Two input shafts, one inside the other.** The outer input shaft is hollow and carries the even gears; the inner
   shaft runs through it and carries the odd gears.
   - https://www.howstuffworks.com/dual-clutch-transmission.htm
   - https://en.wikipedia.org/wiki/Direct-shift_gearbox ("the shafts within the gearbox are hollow and also concentric")
5. **Preselection.** While the car drives in a gear of one group, the gearbox has already selected the next gear in the
   other group; the alternate clutch pack's gear can be pre-selected.
   - https://en.wikipedia.org/wiki/Dual-clutch_transmission
   - https://en.wikipedia.org/wiki/Direct-shift_gearbox
6. **The shift: one clutch disengages as the other engages, so torque to the wheels is not interrupted.**
   - https://en.wikipedia.org/wiki/Dual-clutch_transmission
   - https://www.howstuffworks.com/dual-clutch-transmission.htm (gears change "without interrupting the power flow")
7. **Computer control.** Electronics and hydraulics (the mechatronic unit) operate the clutches and select gears; the
   driver only asks with paddles or the lever.
   - https://www.howstuffworks.com/dual-clutch-transmission.htm
8. **When accelerating, the next higher gear is preselected. A sudden downshift needs the actuators to de-select the
   waiting gear first, so it takes longer than a clutch swap.** Wikipedia: "relatively lengthy shift time when
   shifting to a gear ratio which the transmission control unit did not anticipate".
   - https://www.torque.com.sg/features/dual-clutch-why-downshifts-slower
   - https://en.wikipedia.org/wiki/Direct-shift_gearbox
9. **The idle shaft "spins along".** With its clutch open and the next gear locked to the output, the idle input shaft is
   turned backwards from the wheels through that gear (it turns slower than the engine in the higher gear). At the
   shift the engine speed drops to the new shaft's speed as the clutches swap. (Follows from facts 4 to 6 and gear
   ratios; shown, not stated as a number.)

## Simplifications (labelled on screen "SIMPLIFIED")
- Four forward gears drawn (1 to 4), no reverse; real units have 6 to 8 speeds and usually two output shafts.
- Clutches drawn as two dry single-plate discs side by side around a shared engine-driven plate (like the VW DQ200,
  which uses "two single-plate dry clutches of similar diameter"); many DCTs use concentric wet clutch packs.
- One output shaft, tooth counts (module 6, centre distance 90): 1st 10:20, 2nd 13:17, 3rd 15:15, 4th 17:13.
- Animation slowed.

## Misconceptions avoided
- Not "8 milliseconds" (unproven).
- A DCT is not a manual with a robot clutch pedal only: it is two half-gearboxes, and the next gear is already engaged.
- Not "never slow": unanticipated shifts (sudden downshift) take longer.

## Context (not stated in narration, used in the description)
- Idea by Adolphe Kégresse (1939); Porsche PDK raced in the 962 C (1985); first series-production car: 2003 VW Golf R32
  (DSG). https://en.wikipedia.org/wiki/Dual-clutch_transmission
