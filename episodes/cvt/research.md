# CVT (continuously variable transmission): research

Facts the video states, each with a source.

1. **A CVT feels like a "rubber band": floor it and the engine jumps to high RPM and stays there while the car
   gradually picks up speed.** Motor1: "the engine may immediately climb to a high RPM and remain there while the
   vehicle gradually picks up speed"; engine noise doesn't track road speed the way drivers expect.
   https://www.motor1.com/news/814846/what-actually-makes-the-cvt-so-bad/
   HowStuffWorks: the engine "revs up toward the rpms at which it produces the most power, and then it stays there."
   https://auto.howstuffworks.com/cvt.htm
2. **The engine has a sweet spot / makes its greatest power at one speed; a CVT can hold it there.** Wikipedia: the
   ratio can be changed "to allow the engine to turn at the speed at which it produces the greatest power"; Lubrizol:
   the goal is to "keep the engine speed at a specific point or sweet spot".
   https://en.wikipedia.org/wiki/Continuously_variable_transmission
   https://360.lubrizol.com/2015/CVTs-Part-1-Principles-and-Types
3. **A conventional gearbox has a few fixed ratios, so engine speed drops at every upshift (sawtooth) and leaves
   that sweet spot.** HowStuffWorks (comparison with conventional transmissions: fixed number of gear ratios).
   https://auto.howstuffworks.com/cvt.htm
4. **Common car CVT = two variable-diameter pulleys, each made of two cone-shaped halves, linked by a metal belt.**
   Wikipedia: "two variable-diameter pulleys", each with "two cone-shaped halves that move together and apart".
   HowStuffWorks: "Each pulley is made of two 20-degree cones facing each other." Honda: drive pulley, driven
   pulley and a metal belt. https://global.honda/innovation/technology/automobile/CVT-picturebook.html
5. **Cones closer together -> belt rides higher (bigger circle); apart -> belt sinks lower. One pulley grows while
   the other shrinks** (belt length is fixed). Wikipedia: "the effective diameter of the pulley is dependent on the
   distance between the two halves"; both change together, one growing as the other shrinks. HowStuffWorks:
   cones far apart -> "the belt rides lower in the groove".
6. **Hydraulic pressure moves the cones** (in car CVTs). Honda: "The two pulleys are hydraulically controlled
   according to driving parameters, such as accelerator position and vehicle speed." HowStuffWorks: CVTs "may use
   hydraulic pressure, centrifugal force or spring tension". Lubrizol: hydraulic pressure keeps the belt clamped.
7. **The steel push belt pushes rather than pulls.** Van Doorne patent US4080841: "the torque is transmitted using a
   pushing force, which is transmitted by the array of push elements", elements slide on an endless carrier.
   https://patents.google.com/patent/US4080841
8. **It is hundreds of steel elements threaded on thin steel bands (ring packs).** Bosch: "made up of hundreds of
   individual specially designed steel elements" on two loop packs of 6 to 12 high-alloy steel rings.
   https://www.bosch-mobility.com/en/solutions/transmission-technology/pushbelt
   kfz-tech: about 400 push links per belt, 6 to 12 rings per side.
   https://www.kfz-tech.de/Engl/Buchprojekte/Getriebe/Schubgliederband.htm
9. **Some CVTs now simulate gear shifts so they feel normal.** Motor1: some manufacturers added programmed shifts
   that "imitate the behavior of a conventional automatic transmission". Honda: under full throttle "the gear ratio
   and engine speed are controlled in steps". https://global.honda/innovation/technology/automobile/CVT-picturebook.html
10. **A computer controls the ratio.** Honda: "Pulley hydraulics are controlled with high precision in sync with
    engine control", according to accelerator position and vehicle speed.

## Unsure / resolved
- Not every car CVT uses a push belt: some (e.g. Audi multitronic, Subaru Lineartronic) use a chain, which pulls.
  The narration only says "this belt" for the steel push belt we animate, and the description mentions chains.
  We do not claim "most".
- In real units only one cone half of each pulley moves (diagonally opposite). The animation does the same; cone
  angle is exaggerated (real ~11 deg) and the motion is slowed. Labelled "SIMPLIFIED · SLOWED".
- "Power peak" under full throttle: classic CVT calibrations hold the engine near peak-power RPM at wide-open
  throttle (HowStuffWorks, Wikipedia); many modern ones step instead (fact 9), so line 9 covers that.
- No ratio numbers are spoken. The on-screen ratio readout comes from the animated geometry, labelled as such.

## Misconceptions avoided
- Nothing in a CVT is rubber or stretches; the "rubber band" is the engine speed staying put while road speed rises.
- A CVT has no fixed gears to shift between (except simulated steps in software).
