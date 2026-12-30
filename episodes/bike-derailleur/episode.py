"""Episode: how a bike derailleur actually works. See research.md for every fact.
Open loop: "Click the shifter, and your chain climbs onto a bigger gear mid pedal stroke. But the derailleur never even
touches that gear. So what lifts the chain?" is paid off in the key beat (the BIGGER COG does the lifting: its ramps and
shaped teeth snag the chain the derailleur has only pushed sideways, and carry it up as the cog turns; that's why you
must keep pedaling). Re-hook: "But it only pushes the chain sideways. So how does it climb?".
Different structure from the last five (planetary dusk driveway + face-on gearset, limited slip night snowy rear view +
flat axle section, garbage truck street side + tailgate section, radial airfield head-on, jet night takeoff): a SUNRISE
HILL CLIMB side profile of a bike (silhouette rider, no face), a thumb-shifter inset that clicks, a dive to the rear
cassette (side view, chain running), then a REAR VIEW blueprint of the cassette stack and the parallelogram (cable pull vs
spring, one cog per click, real link kinematics, the chain leaning), a SIDE CLOSE-UP of the shift itself (catch point on
the bigger cog rotating with the cog until the whole wrap is up), and a side view with the sprung cage whose angle is
SOLVED from constant chain length as the chain drops to smaller cogs."""
from ev.gfx import INK, RED

SLUG = "bike-derailleur"
TOPIC = "DERAILLEUR"
SERIES = ("HOW IT WORKS", 23)
SUBTITLE = ["It pushes the chain sideways.", "The cog's teeth lift it on."]
PUNCH = ("IT ONLY AIMS.", "THE COG SHIFTS.")
HOOK_TITLE = [[("HOW A ", INK), ("DERAILLEUR", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "It")
TOPIC_WORD = ("outro", "derailleur.")

LINES = [
    ("hook",    "Click the shifter, and your chain climbs onto a bigger gear mid pedal stroke. "
                "But the derailleur never even touches that gear. So what lifts the chain?"),
    ("what",    "Here's how a bike derailleur really works."),
    ("problem", "The chain has to hop between cogs of different sizes while it's moving, and a bigger cog "
                "needs more chain."),
    ("parts",   "Under the cogs hangs the derailleur. A parallelogram that a cable pulls sideways and a spring "
                "pulls back, plus a cage with two pulleys."),
    ("how",     "Each click pulls a set length of cable, and the top pulley slides one cog over, toward the "
                "bigger gears."),
    ("rehook",  "But it only pushes the chain sideways. So how does it climb?"),
    ("key",     "The bigger cog does the lifting. Ramps and shaped teeth on its side snag the leaning chain and "
                "carry it up as the cog turns. That's why you have to keep pedaling."),
    ("slack",   "Click the other way, and the spring pulls it all back. The chain drops to a smaller cog, and "
                "the sprung cage swings back to take up the slack."),
    ("outro",   "The cable picks the cog. The cog grabs the chain. It only aims. The cog shifts. "
                "That's a derailleur."),
]
GAPS = {"what": 0.15, "problem": 0.15, "parts": 0.2, "how": 0.2, "rehook": 0.25, "key": 0.25, "slack": 0.3,
        "outro": 0.3}
SAY = {"derailleur": "derailer"}
YT_DROP = ["what", "problem"]

META = {
    "title": "How a bike derailleur works (it never touches the gear) #cycling #bike #howitworks",
    "description": (
        "A rear derailleur hangs under the cassette. A parallelogram linkage lets its pulley cage move sideways while "
        "staying parallel to the cogs. On a standard derailleur, pulling the shift cable moves it inward toward the "
        "bigger cogs and a return spring pushes it back out toward the smallest one. An indexed shifter stops it at "
        "set positions, one cog per click.\n\n"
        "The derailleur only moves the chain sideways. The upper (guide) pulley lines the chain up with the next cog, "
        "and ramps and specially shaped teeth on the cassette catch the chain and carry it on as the cog turns, which "
        "is why the chain has to be moving (you have to be pedaling) to shift. The spring-loaded cage with the lower "
        "(tension) pulley swings to take up chain slack when you shift to a smaller cog. Simplified, animation slowed, "
        "sounds synthesized.\n\n"
        "Have you ever tried shifting without pedaling? What happened?"
    ),
    "tags": ["how a derailleur works", "rear derailleur", "bike derailleur", "how bike gears work", "bike shifting",
             "cassette", "parallelogram", "jockey wheel", "bike mechanic", "cycling", "mtb", "road bike"],
    "first_comment": "Next: the wastegate that keeps a turbo from killing the engine, how a CVT works with no gears "
                     "at all, or how a motorcycle sequential gearbox clicks through gears? Vote below",
    "tiktok_caption": "How a bike derailleur works: it never touches the gear, so what lifts your chain? "
                      "#cycling #bike #bikemechanic #howitworks #mtb",
    "sources": [
        "https://www.parktool.com/en-us/blog/repair-help/how-a-rear-derailleur-works",
        "https://en.wikipedia.org/wiki/Derailleur",
        "https://www.cyclingnews.com/features/how-does-a-rear-derailleur-work",
        "https://www.sheldonbrown.com/harris/derailers-rear.html",
        "https://www.singletracks.com/mtb-gear/teeth-ramps-and-link-plates-how-modern-bike-shifting-works-from-chain-to-cog/",
        "https://en.wikipedia.org/wiki/Hyperglide",
    ],
}
