# Research: how a carburetor works (the atmosphere pushes the fuel)

Searched 2027-01-01 (scheduled run). Every claim the narration makes, with its source.

## Facts stated in the video
1. **"Nothing really sucks": suction is a pressure difference; the higher-pressure side does the pushing.**
   Wikipedia "Suction": suction is "the movement of gases or liquids along a pressure gradient"; "a fluid tends to
   move from the region of higher pressure toward the region of lower pressure"; straw example: "the atmospheric
   pressure on the fluid in the glass pushes the liquid up through the straw"; fluids "exert pressure by pushing
   rather than by producing a negative absolute pressure that pulls objects." https://en.wikipedia.org/wiki/Suction
   (The hook calls the common phrasing "the engine sucks fuel out" a simplification, not a lie: the engine's
   intake strokes create the airflow that lowers the pressure; the push comes from the atmosphere.)
2. **No computer: a carburetor meters fuel purely mechanically / by airflow.** Wikipedia: the carburetor mixes fuel
   with the air using the pressure drop of the venturi; "before fuel injection, virtually all engines relied on ...
   carburetors" (explainthatstuff). https://en.wikipedia.org/wiki/Carburetor ,
   https://explainthatstuff.com/how-carburetors-work.html
3. **Gasoline needs almost fifteen times its weight in air to burn completely** (stoichiometric ~14.7:1, by mass).
   explainthatstuff: "the ratio is usually around 14.7 parts of air to 1 part of fuel"; "a car engine needs 14.7
   times more air than fuel." The narration says "almost fifteen" and "to burn completely" (stoichiometric = all
   fuel and oxygen used). Real carbs run a bit richer at idle / full load; the video says the mix "has to hold",
   i.e. stay right across the range, not that it is exactly 14.7 everywhere.
4. **Fuel waits in a float bowl; a float shuts a needle valve so the level stays constant.** Wikipedia: "a floating
   inlet valve" regulates fuel into the float chamber to keep a constant level. RevZilla: the float controls a
   needle that seats on a seat so the bowl does not overfill. https://www.revzilla.com/common-tread/how-does-a-carburetor-work
5. **A tube/nozzle runs from the bowl into the narrowest part of the air passage, the venturi.** Wikipedia: fuel
   enters the air stream at the narrow part through small tubes from the main jet. AOPA: fuel is "sent to the main
   discharge nozzle from the float chamber"; the venturi "draws fuel out of the main discharge nozzle".
   https://www.aopa.org/news-and-media/all-news/2012/april/flight-training-magazine/how-it-works
6. **Opening the throttle lets more air in; in the narrow waist the air speeds up and its pressure drops.**
   Wikipedia (Bernoulli): air speeds up at the narrow point, pressure falls. explainthatstuff: the narrow section
   makes air "speed up and causes its pressure to fall"; throttle: "The more the throttle is open, the more air
   flows through the carburetor."
7. **The bowl is vented, so atmospheric pressure on the fuel forces it through the metering passages into the
   low-pressure stream.** Holley: "The first thing required for a carburetor to function properly is atmospheric
   pressure"; "Most carburetors will have a vent tube that acts as a 'port' to the fuel bowl"; atmospheric pressure
   "forces the fuel to move through the metering passages as required based on engine demand."
   https://www.holley.com/blog/post/carb_class_basic_principals_of_carburetor_operation/
8. **It enters as a mist (atomized).** Holley: low pressure pulls "atomized fuel from the booster venturi".
   Wikipedia: Maybach's float-fed carburetor had an "atomizer nozzle".
9. **More air -> faster flow, lower pressure -> more fuel (the airflow meters its own fuel).** Wikipedia: the
   throttle controls how much air enters; more air means faster flow, lower pressure and more fuel drawn in.
   Physics check for the animation: venturi pressure drop dp ~ rho v^2 / 2 ~ Q^2; flow through the jet ~ sqrt(dp)
   ~ Q, so fuel flow rises in proportion to airflow (the animation's readouts use exactly this).
10. **A tiny brass jet sets the ratio.** RevZilla: jets are replaceable brass pieces with precisely drilled holes;
    hole size sets how much fuel enters the mixture.
11. **Cold start: a choke plate closes at the top; pressure in the carburetor drops further and the mix gets
    richer.** Wikipedia: partially closing the choke restricts airflow, raising the vacuum in the main circuit and
    drawing more fuel through the main jets for cold starts. explainthatstuff: "If the choke is closed, less air
    flows ... a fuel-rich mixture." RevZilla: choke = a flap that restricts airflow so the engine runs rich. The
    choke plate sits in the air horn above the venturi (Wikipedia diagram / explainthatstuff diagram).

## Simplifications (say so on screen: "SIMPLIFIED · ONE BARREL", "ANIMATION SLOWED")
- Drawn as a single-barrel downdraft carb with one main circuit. Real carbs add an idle circuit (fuel from a port
  near the closed throttle), an accelerator pump and often a power valve and booster venturis (Wikipedia). The
  narration never claims the main circuit is the only one.
- The hook's engine bay is a generic classic pickup V8 with a round air cleaner; no brand, no badge.

## Misconceptions avoided
- "The engine sucks the fuel up" — reframed: the engine creates airflow; the pressure difference moves the fuel and
  the atmosphere supplies the push (items 1, 7).
- Not claiming a specific last carbureted car/model year (sources disagree). Not stating psi numbers.

## Sources
- https://en.wikipedia.org/wiki/Suction
- https://en.wikipedia.org/wiki/Carburetor
- https://www.holley.com/blog/post/carb_class_basic_principals_of_carburetor_operation/
- https://explainthatstuff.com/how-carburetors-work.html
- https://www.revzilla.com/common-tread/how-does-a-carburetor-work
- https://www.aopa.org/news-and-media/all-news/2012/april/flight-training-magazine/how-it-works
