"""Episode: how a turbo wastegate actually works. See research.md for every fact.
Open loop: "Floor a turbo car, and the boost needle climbs, then stops dead on the same number every time. So what's
holding it back?" is paid off in the key beat (the BOOST ITSELF opens the wastegate: boost in the actuator can beats
the spring, the door opens, exhaust skips the turbine, boost settles at the spring's pressure). Re-hook: "But the
spring holds the door shut. So who opens it?".
Different structure from the last five (derailleur sunrise hill climb + rear-view parallelogram, planetary dusk
driveway + face-on gearset, limited slip night snowy rear view, garbage truck street side, radial airfield head-on):
a DAYTIME DRIVER'S-EYE view of a highway on-ramp with an A-pillar boost gauge whose needle stops dead (ghost needle
keeps going into the red), an x-ray to a whole-system loop diagram (engine -> exhaust -> turbine -> shaft ->
compressor -> engine) with a runaway feedback ring, then a CUTAWAY of the turbine housing with the bypass door and
the actuator can (diaphragm, spring, rod), a force-balance bar pair, a live boost-vs-time trace that settles on the
spring line, and an ECU + bleed solenoid on the reference hose."""
from ev.gfx import INK, RED

SLUG = "wastegate"
TOPIC = "WASTEGATE"
SERIES = ("HOW IT WORKS", 24)
SUBTITLE = ["A door that lets exhaust skip the turbine,", "opened by the boost itself"]
PUNCH = ("THE BOOST OPENS", "ITS OWN DOOR.")
HOOK_TITLE = [[("HOW A ", INK), ("WASTEGATE", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "the", 1)        # "The boost opens its own door."
TOPIC_WORD = ("outro", "wastegate.")

LINES = [
    ("hook",    "Floor a turbo car, and the boost needle climbs, then stops dead on the same number every time. "
                "So what's holding it back?"),
    ("what",    "Here's how a turbo wastegate really works."),
    ("problem", "More boost makes more exhaust, which spins the turbine even faster. Left alone, that loop would "
                "spin the turbo until it broke."),
    ("parts",   "So beside the turbine sits a little door, the wastegate. A rod links it to a can with a diaphragm "
                "and a spring inside."),
    ("how",     "A hose feeds boost from the compressor into that can, pushing the diaphragm against the spring."),
    ("rehook",  "But the spring holds the door shut. So who opens it?"),
    ("key",     "The boost itself. Once it beats the spring, the rod swings the door open, and exhaust skips the "
                "turbine. The turbo slows, boost drops, and the door eases back. It settles right at the spring's "
                "pressure."),
    ("ecu",     "Want more boost? The engine computer pulses a solenoid that bleeds air off that hose, so the door "
                "stays shut longer."),
    ("outro",   "Boost pushes, the spring pushes back. The boost opens its own door. That's a wastegate."),
]
GAPS = {"what": 0.15, "problem": 0.15, "parts": 0.2, "how": 0.2, "rehook": 0.25, "key": 0.25, "ecu": 0.3,
        "outro": 0.3}
SAY = {}

META = {
    "title": "How a turbo wastegate works (the boost opens its own door) #turbo #cars #howitworks",
    "description": (
        "A wastegate is a valve that lets exhaust bypass the turbine, so the turbo can't keep spinning faster. In the "
        "basic setup a hose carries boost pressure from the compressor side to an actuator: a can with a diaphragm "
        "and a spring linked by a rod to the wastegate valve. The spring holds the valve shut until boost pushing on "
        "the diaphragm beats it. Then the valve opens, exhaust skips the turbine, the turbo slows and boost settles "
        "near the spring's pressure.\n\n"
        "To run more boost, the engine computer pulses a boost control solenoid that bleeds pressure off the "
        "actuator hose, so the wastegate stays shut longer. Many modern cars use electronic wastegate actuators "
        "instead. Simplified, animation slowed, numbers are examples, sounds synthesized.\n\n"
        "Internal or external wastegate: which would you run?"
    ),
    "tags": ["how a wastegate works", "wastegate", "turbo wastegate", "boost control", "wastegate actuator",
             "boost controller", "how a turbo works", "turbocharger", "boost creep", "car mechanics",
             "how cars work", "engineering explained"],
    "first_comment": "Next: how a motorcycle sequential gearbox clicks through gears, how an intercooler cools boost, "
                     "or how a dual-clutch gearbox shifts so fast? Vote below",
    "tiktok_caption": "How a turbo wastegate works: your boost stops at the same number every time, so what's holding "
                      "it back? #turbo #cartok #wastegate #howitworks #carsoftiktok",
    "sources": [
        "https://en.wikipedia.org/wiki/Wastegate",
        "https://www.hpacademy.com/technical-articles/wastegate-setup-understanding-the-basics-of-boost-control/",
        "https://www.garrettmotion.com/knowledge-center-category/racing-and-performance/how-turbocharger-wastegates-work-internal-vs-external",
        "https://perrin.com/blog/post/boost-control-systems-explained-part-1",
        "https://support.haltech.com/portal/en/kb/articles/how-turbo-boost-control-works",
        "https://www.pistonheads.com/news/general-pistonheads/what-is-a-turbocharger-wastegate-ph-explains/37582",
        "https://thedrive.com/guides-and-gear/how-does-a-turbo-wastegate-work",
    ],
}
