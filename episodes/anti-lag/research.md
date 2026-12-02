# Anti-lag: research

Sources read 2026-12-02. Every claim the narration makes is below.

## Facts stated in the video
1. **Rally cars bang and spit flames off throttle, on purpose.** Anti-lag "shoot[s] flames because the air/fuel mixture is very, very rich", triggered "when you lift off the throttle"; the popping is the sound of "wooded rally stages". https://www.thedrive.com/cars-101/39960/what-is-anti-lag . Anti-lag keeps turbos spun "by causing ignitions in the exhaust path itself" (Jalopnik, below). "The technology later became common in rally cars." https://en.wikipedia.org/wiki/Antilag_system ; "Today's WRC cars still use turbos and anti-lag systems." https://whichcar.com.au/features/anti-lag-turbo-systems
2. **A turbo is spun by exhaust gas; shaft to the compressor.** "a turbocharger is a turbine fan that is spun by the exhaust your engine makes", with the turbine and compressor on a common shaft. https://jalopnik.com/1881362/what-casuses-turbo-lag-explained/ . "Exhaust gasses spin the turbo ... force it into the engine." https://www.thedrive.com/guides-and-gear/what-is-turbo-lag
3. **Off throttle, the exhaust dies down and the turbo slows; back on the gas you wait for it to spool (turbo lag).** "when your car is coasting or idling and making comparatively little exhaust, the turbine slows down." "Once you put your foot down, it takes a second to build up enough exhaust pressure to get it spooled again." (Jalopnik, above)
4. **Early lag "could be as long as two seconds"** "according to drivers of the time" (WhichCar, above). NOT stated in the final cut (trimmed for length).
5. **How anti-lag works: throttle held slightly open, extra fuel, very late spark.** "It works by retarding ignition timing and adding extra fuel (and sometimes air)." The "throttle kick" system "is combined with ignition timing retardation and slight fuel enrichment"; a solenoid can hold the throttle slightly open (12-20 degrees). (Wikipedia, above). HP Academy forum (tuners): the usual method is to hold the throttle partly open and run the ignition "very late" so the burn happens in the exhaust. https://www.hpacademy.com/forum/general-tuning-discussion/show/types-of-anti-lag/
6. **The mixture is still burning as it leaves, and combusts in the hot exhaust manifold in front of the turbine; that keeps the turbo spinning.** "The excess fuel/air mixture escapes through the exhaust valves and combusts in the hot exhaust manifold"; exhaust pressure and temperature with increased mass flow "are enough to keep the turbocharger spinning at high speed." (Wikipedia). "pumping fuel and retarding the timing will create a combustion event closer to the turbine, which will keep the turbo spooled up" (HP Academy forum). The explosions "keep the turbo spooled" (Autopian, below).
7. **So boost is there the moment you're back on the throttle.** Anti-lag "is used to keep the turbo' spinning by keeping the exhaust gases flowing though it" so boost is ready when the throttle reopens (HP Academy forum); "It keeps your turbocharger spinnin' so when you get onto the gas" (The Drive).
8. **It's brutal on the turbo and the exhaust manifold.** ALS places large stress on the engine, turbo and exhaust manifold; overuse "can cause damage to the turbine wheel, exhaust manifold, and more." (Wikipedia). The explosions "put a lot of extra stress on the exhaust manifold and the turbocharger" https://www.theautopian.com/ford-anti-lag-explained . HP Academy: "rather hard on the hot side of the system."
9. **Most systems switch off when the engine runs too hot.** "In most applications, the ALS is automatically deactivated to prevent overheating when the coolant reaches a temperature of 110–115 °C." (Wikipedia)
10. **Ford's road-car version holds the throttle open but adds no fuel, pumping air to keep the turbo primed.** Ford's system keeps the throttle open for up to three seconds after a lift, running the engine "like a big air pump"; the injectors are "kept idle during the anti-lag process to reduce heat build-up in the turbochargers." Applies to Ford GT, Bronco Raptor, Ranger Raptor. (Autopian, above). WhichCar: the GT's system manages "the throttle opening and fuel delivery" and won't produce fiery tailpipes.

## Unsure, and how it was resolved
- **Exact spark timing / fuel amount:** sources give no consistent number (forum: "around -10 degrees", reference unstated). The video says "really late", no number.
- **Throttle opening:** Wikipedia's 12-20 degrees is for one variant. The video says "cracked open", no number. Some systems use a separate air bypass instead of the throttle; the video shows the throttle-kick version only.
- **Turbo speed figures:** not stated (no reliable figure for ALS operation). The on-screen turbo speed is a relative bar, no numbers.
- **"Rally teams throw turbos away every event":** not sourced. Not claimed.
- **Origin (Ferrari F1, Audi rally):** sources agree loosely but it isn't needed; not stated.

## Model behind the animation
Turbo speed is a first-order spool model: turbine power from exhaust energy (high at full throttle, near zero coasting, high with anti-lag burning) against drag. Two traces on the same graph (no anti-lag vs anti-lag) through the same lift-and-reapply. Relative units, labelled as such. Combustion in the manifold is shown as flame bursts timed to exhaust-valve openings (4 cylinders, firing every 180 degrees), slowed.

## Misconceptions avoided
- "Anti-lag is a misfire / a broken engine": it is a deliberate strategy.
- "Pops and bangs tunes on road cars are anti-lag": not claimed either way.
- "Anti-lag adds power": it doesn't add peak power; it removes the wait for boost.
