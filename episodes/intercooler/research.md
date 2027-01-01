# INTERCOOLER — research notes

Every fact the narration states, with a source. Unsure items and how they were resolved.

| # | Claim in the script | Source |
|---|---------------------|--------|
| 1 | An intercooler is a restriction: boost in is higher than boost out; "fifteen pounds in, maybe thirteen out" (Haltech's own example: "if we put 15 pounds into the intercooler we might only get 13 pounds out") | https://support.haltech.com/portal/en/kb/articles/how-intercoolers-work |
| 2 | Compressing air heats it ("the process of compressing the air also heats it up"); any increase in boost also increases intake air temperature | https://support.haltech.com/portal/en/kb/articles/how-intercoolers-work ; https://www.pistonheads.com/news/general/what-is-an-intercooler-ph-explains/37743 |
| 3 | Charge air out of a turbo at 100 °C or more is common (Haltech); it "can be well above 200 degrees Celsius" depending on boost (Garrett) → script: "a hundred degrees Celsius or more" | Haltech (above) ; https://www.garrettmotion.com/knowledge-center-category/turbo-replacement/intercoolers-how-do-they-work |
| 4 | The intercooler sits between the turbo and the engine's cylinders; on cars often front-mounted in the bumper / grille opening | Garrett (above) ; https://en.wikipedia.org/wiki/Intercooler |
| 5 | Air-to-air type: charge air flows through it while ambient air flows through its cooling fins; works like the engine's radiator, with charge air inside instead of coolant | PistonHeads (above) ; Wikipedia (above) |
| 6 | Cooler air is denser; cooling forces more air (mass) into the engine; hot intake air means "less oxygen is available to burn with fuel in the cylinder" | Garrett ; PistonHeads ; Haltech ("The lower the temperature – the higher the mass") |
| 7 | Denser air lets more fuel be burned → more power | https://en.wikipedia.org/wiki/Intercooler |
| 8 | Cooler charge is less likely to knock / pre-ignite (so more boost/timing can be used safely) | Wikipedia ; PistonHeads ("increases the chance of detonation and pre-ignition in petrol engines") |
| 9 | Gas density ∝ pressure / absolute temperature (ideal gas law, p = ρRT) — used for the on-screen example | https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/equation-of-state/ |

## On-screen example numbers (labelled EXAMPLE on screen)
- In: 15 psi gauge (29.7 psi absolute), 110 °C (383 K). Out: 13 psi gauge (27.7 psi abs), 45 °C (318 K).
- Density ratio out/in = (27.7/318)/(29.7/383) = 1.12 → "+12 % AIR PER CYLINDER". Computed with the ideal gas law (#9);
  temperatures are within Haltech's "100 °C or more" / "drop the intake temps by more than half".
- Pressure drop: 2 psi, Haltech's example (#1). Real cores vary (fewer than 1 to several psi).

## Misconceptions to avoid
- "The intercooler cools the engine" — no: it cools the intake charge, the engine coolant radiator is separate.
- "It adds boost" — no: it loses a little pressure; the gain is density (oxygen mass), not pressure.
- Don't claim a fixed % power gain; depends on boost, core and ambient temperature.

## Simplifications made on screen
- Single-pass air-to-air core, tube count reduced, fins drawn as a zig-zag. Air-to-water cores are not shown.
- Flow animation slowed; temperature along the core drawn as a smooth gradient.
- Cylinder comparison: dots = oxygen molecules, count scaled from the +12 % example, not literal.
- Car is a generic drawn hatchback (no brand, no badge).
