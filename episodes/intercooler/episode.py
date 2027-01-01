"""Episode: how an intercooler actually works. See research.md for every fact.
Open loop: "An intercooler actually costs you boost. Fifteen pounds in, maybe thirteen out. So why does it make more
power?" is paid off only in the key beat (the engine burns oxygen, not pressure: cold air is denser).
Re-hook: "So the air comes out colder, at lower pressure. Where's the gain?".
Different structure from the last five (carburetor frosty look DOWN into an engine bay, moto gearbox rider's-eye at a
red light, dual clutch night race track, wastegate driver's-eye on-ramp, derailleur sunrise hill): a HEAD-ON view of a
generic hatchback driving toward the camera on a blazing-hot midday highway (heat shimmer, sun glare), x-ray window in
the lower grille shows the core with IN 15 / OUT 13 pressure tags; the camera dives into the grille -> a 3/4
orthographic air-to-air core (stacked flat tubes, zig-zag fins, end tanks) fed by a turbo compressor, charge
particles cooling red -> cyan along the tubes, ambient air streaking through the fins and leaving warm; live
temperature + pressure tags on both end tanks; then two cylinders side by side filled with oxygen dots from the
ideal gas law (+12 %), and a knock-margin meter.
"""
from ev.gfx import INK, RED

SLUG = "intercooler"
TOPIC = "INTERCOOLER"
SERIES = ("HOW IT WORKS", 28)
SUBTITLE = ["Less pressure, less heat:", "denser air, more oxygen"]
PUNCH = ("COLD AIR IS", "MORE AIR.")
HOOK_TITLE = [[("HOW AN ", INK), ("INTERCOOLER", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "Cold")           # "Cold air is more air."
TOPIC_WORD = ("outro", "intercooler.")

LINES = [
    ("hook",    "An intercooler actually costs you boost. Fifteen pounds in, maybe thirteen out. "
                "So why does it make more power?"),
    ("what",    "Here's how an intercooler actually works, and it's not about pressure at all."),
    ("problem", "Squeezing air heats it up. Out of the turbo, the charge can hit a hundred degrees Celsius or more, and hot air is thin air."),
    ("parts",   "So the hot air takes a detour, through a core of thin tubes wrapped in fins, often right behind "
                "the bumper."),
    ("how",     "Outside air rushes through the fins and carries the heat away. It's a radiator, but with boost "
                "inside instead of coolant."),
    ("rehook",  "So the air comes out colder, at lower pressure. Where's the gain?"),
    ("key",     "The engine doesn't burn pressure. It burns oxygen. Cold air is denser, its molecules packed closer "
                "together, so every cylinder fills with more of them, even on a little less boost."),
    ("result",  "More oxygen lets more fuel burn, and cooler air is less likely to knock, so the engine can be tuned "
                "to run harder."),
    ("outro",   "It doesn't add boost, it takes heat away. Cold air is more air. That's an intercooler."),
]
GAPS = {"what": 0.15, "problem": 0.2, "parts": 0.2, "how": 0.2, "rehook": 0.25, "key": 0.3, "result": 0.25,
        "outro": 0.3}
SAY = {}

META = {
    "title": "How an intercooler works (it costs boost, so why more power?) #cars #turbo #howitworks",
    "description": (
        "Compressing air heats it, so the charge leaving a turbo can be 100 °C or more. An air-to-air intercooler "
        "sends that hot charge through a core of thin tubes wrapped in fins, usually in the nose of the car, where "
        "outside air flowing through the fins carries the heat away, like a radiator with boost inside instead of "
        "coolant.\n\n"
        "The core is a restriction, so a little pressure is lost on the way through (for example 15 psi in, 13 psi "
        "out). But the engine burns oxygen, not pressure: colder air is denser, so each cylinder still takes in more "
        "air mass, which lets more fuel burn, and the cooler charge is less prone to knock. Example numbers, "
        "simplified single-pass core, animation slowed, sounds synthesized.\n\n"
        "Front-mount or top-mount: which do you run?"
    ),
    "tags": ["how an intercooler works", "intercooler explained", "intercooler", "turbo intercooler",
             "charge air cooler", "front mount intercooler", "turbo explained", "boost", "intercooler animation",
             "car engineering", "engineering explained"],
    "first_comment": "Next: how a blow-off valve works, how a motorcycle quickshifter shifts without the clutch, "
                     "or how a throttle body works? Vote below",
    "tiktok_caption": "How an intercooler works: it actually costs you boost. So why does it make more power? "
                      "#intercooler #turbo #cars #carsoftiktok #howitworks",
    "sources": [
        "https://support.haltech.com/portal/en/kb/articles/how-intercoolers-work",
        "https://www.garrettmotion.com/knowledge-center-category/turbo-replacement/intercoolers-how-do-they-work",
        "https://www.pistonheads.com/news/general/what-is-an-intercooler-ph-explains/37743",
        "https://en.wikipedia.org/wiki/Intercooler",
        "https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/equation-of-state/",
    ],
}
