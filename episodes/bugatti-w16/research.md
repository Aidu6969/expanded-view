# W16 — research notes (Bugatti Chiron's W16, sequential turbos)

Every fact the narration states, with a source.

| # | Claim in the script | Source |
|---|---------------------|--------|
| 1 | The Chiron's engine has sixteen cylinders and four turbochargers | Bugatti Geneva 2016 press release: "eight-litre W16 engine ... fitted with four larger, higher-performance turbochargers" — https://newsroom.bugatti.com/press-releases/geneva-international-motor-show-2016 |
| 2 | It pulls away on just two of them; the other two join at about 3,800 rpm | Same release: "the Chiron moves off the mark with only two turbochargers in operation. The other two units are only activated at about 3,800 rpm." Jalopnik: "below 3,800 in the case of the Chiron" — https://jalopnik.com/the-incredible-tech-in-the-new-bugatti-chiron-the-worl-1761998342 |
| 3 | Two banks of eight; each bank a staggered (zigzag) narrow 15-degree V | EngineLabs: "two banks of eight staggered cylinders (themselves arranged in a 15-degree V) ... think two VR8 engines mated at 90 degrees" — https://www.enginelabs.com/news/the-end-of-an-era-bugattis-w16-will-be-the-last-of-its-kind ; Wikipedia: "two narrow-angle VR8 engines ... mated at an included angle of 90 degrees" — https://en.wikipedia.org/wiki/Bugatti_W16_engine |
| 4 | Banks 90 degrees apart on one crankshaft | Bugatti: two eight-cylinder blocks "set at an angle of 90 degrees to one another" — https://newsroom.bugatti.com/press-releases/bugatti-w16-engine-the-last-of-its-kind ; Wikipedia: "on a common crankshaft" |
| 5 | Four rows of cylinders, the front view makes a W | Jalopnik: "two eight-cylinder blocks at a 90-degree angle, meaning it had four rows of four cylinders"; "Two of these VR arrangements are placed on one crankshaft to form a W engine" — https://jalopnik.com/2188552/different-w-engine-types/ |
| 6 | Eight litres, no bigger than a V12 | Bugatti: "8.0 liters"; "No bigger than a V12, and weighing around 400kg" (last-of-its-kind release) |
| 7 | Each bank feeds two turbochargers; each supplies air for around 380 horsepower | Bugatti last-of-its-kind release: four exhaust gas turbochargers, two per bank; "each charger must supply air for approximately 380 PS" (380 PS ≈ 375 hp, hence "around"; on screen "~380 PS") |
| 8 | A turbo needs exhaust to spin; little exhaust at low revs -> lag; staging is there to minimize lag | Jalopnik Chiron article: "To minimize turbo lag, at low engine speeds—below 3,800 in the case of the Chiron—" only the first turbo works. General turbo principle (exhaust drives the turbine). |
| 9 | A valve shuts two turbos out, then opens | Bugatti: the turbocharger "that can be deactivated" is the same size as the permanently running one, and the exhaust gas valve "has to be able to withstand temperatures of 980 degrees Celsius" (last-of-its-kind release). Bugatti doesn't publish the valve layout, so the video shows a generic valve symbol only. |
| 10 | 1,600 Nm, flat from 2,000 to 6,000 rpm | Bugatti Geneva 2016: "1,600 Nm between 2,000 and 6,000 rpm"; "an absolutely linear power curve from 2,000 rpm" |

Description-only facts: 64 valves (EngineLabs / Wikipedia), firing gaps of 45 degrees (Bugatti), 1,500 PS (Bugatti).

## Unsure items and how they were resolved
- **"A Bugatti" vs "a Chiron":** the Veyron ran its four turbos in parallel (Jalopnik: the two-stage system replaced
  "the parallel system in the Veyron"), and today's Tourbillon uses a different engine. So the hook names the Chiron.
- **Series vs parallel staging:** Jalopnik guessed the Chiron's turbos run in series ("likely"); Bugatti says the
  switchable and permanent turbos are the same size and that two are used to move off and all four above ~3,800 rpm.
  The script only says what Bugatti says (two first, then all four) and the schematic shows the switchable pair
  being cut off from the exhaust, without claiming how the plumbing is arranged.
- **Firing order:** Bugatti calls it asymmetric with 45-degree gaps; the actual order isn't stated, so the animation
  uses an illustrative order with one power stroke every 45 degrees and the script states no order.
- **Bank pitch / VR offsets:** drawn simplified (rows through the crank centre, not offset).

## Misconceptions to avoid
- It is not a V16 (Bugatti's newer Tourbillon is; the W16 is two VR8s).
- The Veyron's turbos were not sequential; only the Chiron-era engine has the two-stage system.

## Simplifications made on screen
- Animation slowed; crank pins and VR offsets simplified; the spool model (exhaust energy ~ rpm², split over the
  active turbos) is illustrative, not Bugatti data; the torque lead-in below 2,000 rpm is a dashed illustration, only
  the 2,000–6,000 rpm plateau is Bugatti's figure.
- All sounds synthesized from the firing and spool models; the car is a generic hypercar silhouette, no badges.
