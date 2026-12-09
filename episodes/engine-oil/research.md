# How your engine's oil system actually works: research

Researched 2026-12-09. Every claim in the narration maps to a fact below.

## Facts stated in the video
1. **While the engine runs, the crankshaft journals do not touch their bearings; they ride on an oil film
   (hydrodynamic lubrication).** King Engine Bearings, "Engine bearings: information" (technical guide):
   https://images.carid.com/king-engine-bearings/items/pdf/information.pdf — "No contact between the surfaces occurs
   in hydrodynamic lubrication." Vehicle Service Pros, "Proper main and rod bearing oil clearance":
   https://vehicleservicepros.com/service-repair/article/55301370/proper-main-and-rod-bearing-oil-clearance —
   journals should ride on "a supportive film of oil"; "an oil wedge must be generated as the crank turns."
   Narration hedges with "while it runs" because at start-up/shutdown there is boundary contact (King: "Conditions
   for boundary lubrication are realized mainly at low speed friction (engine start and shutdown)").
2. **Oil sits in the pan (sump); a pickup pipe with a strainer reaches the bottom of it.** Wikipedia, "Oil pump
   (internal combustion engine)": https://en.wikipedia.org/wiki/Oil_pump_(internal_combustion_engine) — "A short
   pick-up pipe with a simple wire-mesh strainer reaches to the bottom of the sump."
3. **The pump is driven by the engine.** Same article: "They are typically driven by mechanical geartrains linked
   to the crankshaft."
4. **Oil goes through the filter, then through the engine's oil passages.** Same article: "oil flows through an oil
   filter and sometimes an oil cooler, before going through the engine's oil passages."
5. **Passages feed the main bearings; a hole in each main bearing passes oil into holes drilled through the
   crankshaft, which carry it to the connecting-rod bearings.** King guide: "A main bearing has a hole for passing
   oil to the feed holes in the crankshaft." TPub (US Navy Engineman training manual, crankshafts):
   https://tpub.com/engine3/en3-54.htm — "Lubricating oil under pressure enters the main bearing and is forced through
   the diagonal passage"; "A single diagonal passage is drilled from the outside of a crankshaft web to the center
   of the next main journal."
6. **Another feed goes up to the camshaft(s) in the head; afterwards oil drains back to the pan.** Wikipedia oil
   pump article: overhead-cam carrier bearings are fed "through a restrictor"; "After oil flows through the engine,
   it returns to the oil pan"; "the oil returns to the pan by a series of controlled leaks."
7. **The gap (oil clearance) is a few hundredths of a millimetre.** King guide: passenger cars Cmin = 0.0005 x D,
   Cmax = 0.001 x D (D = journal diameter). Vehicle Service Pros: rule of thumb 0.001 in per inch of journal. For a
   ~50-65 mm journal that is ~0.025-0.065 mm, i.e. "a few hundredths of a millimeter".
8. **The spinning journal drags oil into the narrowing (converging) side of the gap; the squeeze builds pressure
   that lifts the shaft.** King guide: "The pumping action of the journal forces the oil to squeeze through the
   wedge shaped gap generating a pressure." Vehicle Service Pros: "creating a hydro-pressure ramp, which lifts the
   crank main journals into a concentric path."
9. **The oil-pressure warning means stop now; running with low oil pressure can wreck the engine almost at once.**
   Honda owner's manual, "If the Engine oil pressure low warning appears":
   https://techinfo.honda.com/rjanisis/pubs/OM/AH/A3BM2626IOM/enu/details/6616365e329e75-83592423.html —
   "Immediately park the vehicle..."; "Running the engine with low oil pressure can cause serious mechanical damage
   almost immediately."
10. **Without oil supply the film breaks down and surfaces contact (mixed/boundary lubrication -> wear, seizure).**
    King guide: boundary lubrication = metal contact; "If the minimum oil film thickness is 0.000060” or lower,
    mixed lubrication regime occurs frequently." Wikipedia oil pump article: a rod with too little pressure "will
    fail under high load."

## Visual model notes (simplified, stated as illustration)
- Engine cutaway: generic inline-four, wet sump. Path drawn: pan -> pickup + strainer -> pump (at the front, driven
  off the crank) -> filter -> main gallery along the block -> drillings to 5 main bearings -> diagonal crank drillings
  to rod journals -> riser to the head (cam) -> drains back to the pan.
- Bearing close-up: journal eccentric in the shell, clearance exaggerated (label "GAP EXAGGERATED"). Pressure profile
  around the bearing peaks just before the narrowest point, falls to ~zero in the diverging side (King: pressure falls
  to near-atmospheric in the diverging zone). Pressure drawn qualitatively, no numbers.

## Things I was unsure of and how I resolved them
- "Never touches": true only in full-film (hydrodynamic) running; qualified as "while it runs".
- Film thickness numbers vary widely (King gives minimum film down to ~0.00002 in); the narration gives only the
  clearance ("a few hundredths of a millimeter"), which is well sourced, and says "thinner than..." nothing.
- "Pump driven by the engine": true for virtually all conventional engines (some newer engines have variable or
  electric auxiliary pumps); "driven by the engine" is the generic case.
- Common misconception avoided: oil pressure from the pump is NOT what holds the shaft up; the pump supplies oil, the
  rotating journal generates the load-carrying pressure in the wedge. The script says the shaft "drags oil" and the
  squeeze builds the pressure, and the pump "keeps fresh oil coming".
