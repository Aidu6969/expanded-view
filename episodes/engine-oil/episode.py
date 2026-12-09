"""Episode: how your engine's oil system actually works. See research.md for every fact.
Open loop: "Your crankshaft spins thousands of times a minute, and while it runs, it never touches its bearings. So
what's holding it up?" is paid off in the key beat (bearing close-up: the spinning journal drags oil into the narrow
side of the gap, the squeeze builds a pressure hill and the shaft lifts and floats). Second question (rehook): oil is
just a liquid, so how does it carry a shaft hammered by every combustion stroke?
Different structure from the last five (clutch red light + pedal inset, Hellcat street + spectrum, 787B night
straight + oscilloscope, W16 launch + turbo dials, F20C rev limit): a car cruising on a highway at dusk with a live
tach and an x-ray that drops into the bottom end; a side cutaway of an inline-four whose oil circuit lights up
segment by segment (pan, pickup, pump, filter, gallery, main bearings, crank drillings, cam feed, drain); then a
big bearing cross-section with the journal sitting eccentric, an amber oil film coloured by pressure, a polar
pressure hill, a LIFT readout and a GAP gauge; then the oil light and the film collapsing to metal contact."""
from ev.gfx import INK, RED

SLUG = "engine-oil"
TOPIC = "OIL SYSTEM"
SERIES = ("HOW IT WORKS", 13)
SUBTITLE = ["A pump feeds every bearing. The spinning", "shaft squeezes that oil into a cushion."]
PUNCH = ("IT RIDES ON", "A FILM OF OIL.")
HOOK_TITLE = [[("HOW ENGINE ", INK), ("OIL", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "rides")
TOPIC_WORD = ("outro", "oil", 1)

LINES = [
    ("hook",   "Your crankshaft spins thousands of times a minute, and while it runs, it never touches its bearings. "
               "So what's holding it up?"),
    ("what",   "Here's how the oil system in your engine really works."),
    ("pump",   "Oil waits in the pan at the bottom. A pump, driven by the engine, sucks it up through a pickup "
               "and pushes it through the filter."),
    ("gallery", "Then it runs along a passage drilled through the block, and branches off to every main bearing."),
    ("crank",  "Holes drilled through the crankshaft carry it on to the rod bearings. Another line feeds the cams up "
               "top, and it all drains back down to the pan."),
    ("rehook", "But oil is just a liquid. So how does it hold up a shaft that gets hammered by every combustion stroke?"),
    ("key",    "The gap is tiny, a few hundredths of a millimeter. As the shaft spins, it drags oil into the narrow "
               "side of that gap. The oil gets squeezed, the pressure builds, and the shaft lifts. It floats."),
    ("result", "That's why the pump has to keep fresh oil coming, and why the oil light means stop now. Without it, "
               "the film collapses, metal hits metal, and the damage can happen almost immediately."),
    ("outro",  "Your engine doesn't ride on its bearings. It rides on a film of oil. That's your oil system."),
]
GAPS = {"what": 0.15, "pump": 0.2, "gallery": 0.15, "crank": 0.15, "rehook": 0.25, "key": 0.3, "result": 0.3,
        "outro": 0.3}
SAY = {}

META = {
    "title": "How engine oil works: why your crankshaft never touches its bearings #cars #engine #oil",
    "description": (
        "While your engine runs, the crankshaft never touches its bearings. It rides on a film of oil. The oil "
        "waits in the pan, a pump driven by the engine draws it up through a pickup and strainer, pushes it through "
        "the filter and into passages in the block, which feed every main bearing. Holes drilled through the "
        "crankshaft carry it on to the connecting-rod bearings, another feed goes up to the camshafts, and "
        "everything drains back to the pan.\n\n"
        "The bearing gap is only a few hundredths of a millimeter (roughly 0.001 inch per inch of journal). The "
        "spinning journal drags oil into the narrowing side of that gap; the squeeze builds pressure that lifts the "
        "shaft so metal never meets metal. That's hydrodynamic lubrication, and it's why an oil-pressure warning "
        "means stop the engine now. Simplified illustration, gap exaggerated, animation slowed, sounds synthesized."
        "\n\nHow often do you check your oil?"
    ),
    "tags": ["how engine oil works", "engine oil", "oil system", "engine lubrication", "crankshaft bearings",
             "oil pump", "hydrodynamic lubrication", "oil pressure light", "how engines work", "how cars work",
             "car maintenance", "engineering"],
    "first_comment": "Next: how a differential handles every corner, how disc brakes multiply your foot, or how a "
                     "torque converter lets an automatic sit still in drive? Vote below",
    "tiktok_caption": "How engine oil works: your crankshaft never touches its bearings. It floats. "
                      "#engineoil #cars #carsoftiktok #howitworks #mechanic",
    "sources": [
        "https://images.carid.com/king-engine-bearings/items/pdf/information.pdf",
        "https://vehicleservicepros.com/service-repair/article/55301370/proper-main-and-rod-bearing-oil-clearance",
        "https://en.wikipedia.org/wiki/Oil_pump_(internal_combustion_engine)",
        "https://tpub.com/engine3/en3-54.htm",
        "https://techinfo.honda.com/rjanisis/pubs/OM/AH/A3BM2626IOM/enu/details/6616365e329e75-83592423.html",
    ],
}
