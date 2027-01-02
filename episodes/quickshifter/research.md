# Research: how a motorcycle quickshifter works

Searched 2027-01-02 (scheduled run). Every claim the narration makes, with its source.

## Facts stated in the video
1. **A quickshifter does not move the gears; the rider's foot on the lever still does. It only interrupts engine power
   so the gearbox is unloaded.** Wikipedia: the sensor is "a functional part of the gear shift linkage"; the ignition
   and/or fuel supply is cut briefly "to unload the transmission". KTM: a sensor on the shift lever detects the shift
   rod moving and the system cuts ignition; a second sensor detects gear engagement and restores injection.
   https://en.wikipedia.org/wiki/Quickshifter · https://www.ktm.com/en-be/tech-guide/quickshifter.html
   (Hook framing "Everyone says it changes gear for you" is the common assumption, not a claim; the video shows it
   is wrong. Fully automated shifters exist on some bikes, but those are not quickshifters.)
2. **Under power the dogs of the engaged gear are loaded together and can't slide apart; they release once no power
   flows.** RevZilla: normally the rider closes the throttle and pulls the clutch; "once no power flows through the
   transmission, the gears unload and the shift dogs can release the current gear." Motorcyclist: the transmission
   must be unloaded so the gears can slide into the next position. Bennetts: dogs "float" between each other when
   unloaded. https://www.revzilla.com/common-tread/how-does-a-quickshifter-work ·
   https://motorcyclistonline.com/how-quickshifters-work-and-why-theyre-awesome ·
   https://bennetts.co.uk/bikesocial/reviews/products/motorcycle-technology/motorcycle-quickshifters-are-they-safe-how-work
   ("shoves the dogs hard together" / friction pins them: the physical reason the loaded dogs can't slide; shown as a
   simplified force diagram.)
3. **Normal shift: roll off the throttle, pull the clutch, shift.** RevZilla, Motorcyclist (above).
4. **A typical rider's upshift takes about 600 ms.** RideApart: average motorcyclist upshift about 600 ms; skilled
   clutchless upshift about 300 ms; quickshifter goal 50 ms or less; ECU cut "as little as 15 milliseconds".
   https://www.rideapart.com/news/253952/ask-rideapart-how-do-motorcycle-quick-shifters-work/
5. **One sensor on the shift rod: a spring switch or a strain gauge; it reacts to the force of your foot.** Wikipedia:
   mechanical type = linear sensor closing a micro switch at a preset force; electronic type = strain gauge measuring
   applied force, usually rod-mounted. Bennetts: most factory shifters use a sprung switch on the selector rod; HM uses
   a strain gauge that measures force. RevZilla: in-line with the shift rod.
6. **It tells the engine computer to cut the spark or the fuel.** Wikipedia ("ignition and/or fuel supply is cut");
   RevZilla (spark cut on carbureted bikes, fuel cut usual on injected bikes); RideApart ("the ECU briefly cuts either
   ignition or fueling").
7. **For about fifty milliseconds.** Wikipedia: quickshifters usually shift "in less than 50 milliseconds". Bennetts:
   HM Quickshifter Plus default kill time 60 ms, reviewer ran 50 ms, race setting ~30 ms. RideApart: 15 ms up.
   So "about fifty" is a typical value; the screen labels it "~50 ms · TYPICAL".
8. **The dogs go slack, the foot's pressure slides them across, the next gear engages, power returns.** Items 1-2, KTM
   (ignition restored after gear engagement is detected), Bennetts (too short a cut grinds, too long a cut lurches).
9. **You never lift the throttle.** RevZilla: the throttle must stay open on quickshifted upshifts and the quickshifter
   "eliminates the needed motion of the throttle".
10. **Drive is back in a fraction of the time (vs 600 ms).** Item 4 / 7 (under 50 ms vs ~600 ms).
11. **Going down, an auto blipper blips the throttle to match revs.** Motorcyclist: auto-blip allows clutchless
    downshifts and needs ride-by-wire to blip the throttle plates electronically. KTM: on downshifts the system matches
    engine speed to the lower gear. RevZilla: on downshifts revs must rise, the engine is "blipped". Wikipedia:
    bi-directional quickshifters are sometimes called auto blippers.

## Numbers on screen
- 600 ms (typical rider, RideApart), ~50 ms cut (typical, Wikipedia/Bennetts), 300 ms skilled clutchless (RideApart).
- Tach numbers, gear 3 -> 4 and the force threshold are illustrative only (labelled EXAMPLE).

## Simplifications (noted in the description)
- One dog ring shown moving from the current gear to the next; on real bikes the dogs are often on sliding gears and
  consecutive gears may use different forks.
- Animation slowed (50 ms stretched to ~1.5 s), marked ANIMATION SLOWED.

## Misconceptions avoided
- Not "the quickshifter shifts for you" (the foot does). Not "it pulls the clutch" (it doesn't touch the clutch).
- Not "it always cuts fuel" (spark or fuel, depending on the system).
