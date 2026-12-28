# COMPACTOR (rear-loader garbage truck) — research notes

Every fact the narration states, with a source. Unsure items and how they were resolved.

| # | Claim in the script | Source |
|---|---------------------|--------|
| 1 | Rear loaders have a hopper (trough) at the back that bags are thrown into | Wikipedia, Garbage truck: "Rear loaders have an opening into a trough or hopper at the rear" https://en.wikipedia.org/wiki/Garbage_truck |
| 2 | The compactor is hydraulic: a plate/blade scoops waste out of the hopper and presses it against a moving wall | Wikipedia, Garbage truck ("compacts the waste using a hydraulically powered mechanism ... a moving plate or shovel to scoop waste from the hopper and press it against a moving wall") https://en.wikipedia.org/wiki/Garbage_truck ; Stormwater, "The Workhorses of Waste": "hydraulically powered sweep-and-slide blade" https://www.stormwater.com/bmps/article/13004788/the-workhorses-of-waste |
| 3 | Two panels hinged together: the packing (sweep) panel/blade is pivoted to the carrier (slide) panel, which slides in a guide | US 6,398,478 (Wayne Engineering), background: "a packing panel which is pivotally attached to a carrier panel"; "the upper panel slide in a groove and the lower panel rotates at its end controlled by a hydraulic cylinder" https://patents.google.com/patent/US6398478 |
| 4 | Cycle order: blade swings up and back over the refuse (unsweep), panel moves down behind it (unpack), blade sweeps through the hopper (sweep), panel lifts the refuse into the body (pack) | US 6,398,478 background (four travel paths: unsweep, unpack, sweep, pack) https://patents.google.com/patent/US6398478 |
| 5 | The packer forces fresh trash against the trash already in the body | US 6,398,478: "forcing the fresh refuse against the old refuse" https://patents.google.com/patent/US6398478 |
| 6 | The blade's pointed edge applies point pressure to break up bulky items | Wikipedia, Garbage truck (packer blade, "point pressure to break up bulky items") https://en.wikipedia.org/wiki/Garbage_truck |
| 7 | The far end of the pile is the ejector panel; it starts at the rear of the body and gradually moves toward the front as the body fills, only when the packing pressure builds (a pressure-sensed valve lets the ejector cylinder retract) | US 6,398,478 (ejector "gradually moves toward the front"; control "senses that the pressure is high and shifts a valve") https://patents.justia.com/patent/6398478 |
| 8 | In-truck compaction roughly halves the volume of curbside waste, often more ("half its loose volume or less") | Stormwater: curbside waste 10–15 lb/ft³; in-vehicle compaction "should approximately double the density and half the volume" (rough average). Heil DuraPack 5000 brochure: "Compaction 1,000+ lbs. per yd³" (= 37 lb/ft³, i.e. 2.5–3.7x curbside density) https://www.heil.com/wp-content/uploads/2021/09/DuraPack-5000-brochure-2025.pdf |
| 9 | At the dump the tailgate is raised and the ejector pushes the load out | US 6,398,478 (tailgate raised, ejector cylinder extended to push the load out) https://patents.justia.com/patent/6398478 ; Heil DuraPack 5000: 3-stage telescopic ejector cylinder |
| 10 | First truck compactor: 1938 (Garwood Load Packer), doubled a truck's capacity | Wikipedia, Garbage truck ("In 1938, the Garwood Load Packer revolutionized the industry ... The first compactor could double a truck's capacity") https://en.wikipedia.org/wiki/Garbage_truck |
| 11 | "Seconds later the back is empty again" | Heil DuraPack 5000: complete cycle 16–18 s, reload 6–8 s (fast-cycle pump option) |

## Unsure items and how they were resolved
- Compaction ratio: sources range from "about double the density" (Stormwater, rough average) to 1,000+ lb/yd³ (Heil, vs 270–405 lb/yd³ curbside). Script says "half its loose volume or less" — the conservative end, phrased as a lower bound.
- Ejector start position: Wayne patent says it starts at the rear of the body and moves forward as the body fills. Shown that way.
- No pressure numbers on screen: relief pressure is not published; the pack-pressure bar is unit-less with a RELIEF mark. (Heil max operating pressure is 2,500 psi, not stated in the video.)
- "Ten houses"/"a few streets" is rhetorical, no number stated.

## Misconceptions to avoid
- The packer does not just push trash into an empty space; the pressure comes from the ejector holding back.
- The ejector does not start at the cab; it starts near the back and is pushed forward.
- Not all trucks are rear loaders (front and side loaders exist); the video names the rear loader on screen.

## Simplifications made on screen
- Side section, simplified sweep-and-slide geometry (one straight inclined rail, one blade pivot, hopper floor an arc about the low pivot); cylinders drawn schematically.
- Cycles in the key beat are sped up; the pile and pressure are a simple model (ejector steps forward when the pressure bar reaches the relief mark).
- Generic truck, no brand, no people. Sounds synthesized.
