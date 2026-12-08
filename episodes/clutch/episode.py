"""Episode: how a clutch actually works. See research.md for every fact.
Open loop: "Press the clutch, and the engine keeps spinning, but the wheels let go. So what did your foot just pull
apart?" is paid off in the key beat (the release bearing flexes the diaphragm spring like a lever, the pressure plate
backs off about two millimeters, and the disc spins free between the flywheel and the plate). Second idea: the clutch
is ON by default; the spring holds it together and the pedal only ever takes it apart.
Different structure from the last five (Hellcat city street + spectrum, 787B night straight + oscilloscope, W16 launch
+ turbo dials, F20C rev limit, Audi five firing dial): a car stopped at a red light with an in-cabin pedal inset and two
live speed dials (ENGINE vs GEARBOX), x-ray into the bell housing, a 3/4 exploded stack of the real parts that slides
together along the crank axis, a half cross-section with a magnified gap gauge (0 -> 2 mm) and a 4:1 lever readout,
and a slip meter (speed difference, heat) for the bite point."""
from ev.gfx import INK, RED

SLUG = "clutch"
TOPIC = "THE CLUTCH"
SERIES = ("HOW IT WORKS", 12)
SUBTITLE = ["A spring clamps the engine to the", "gearbox. The pedal pulls them apart."]
PUNCH = ("THE SPRING HOLDS ON.", "YOUR FOOT LETS GO.")
HOOK_TITLE = [[("HOW A ", INK), ("CLUTCH", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "spring")
TOPIC_WORD = ("outro", "clutch.")

LINES = [
    ("hook",   "Press the clutch, and the engine keeps spinning, but the wheels let go. "
               "So what did your foot just pull apart?"),
    ("what",   "Here's how a clutch really works, from the engine out."),
    ("parts",  "The flywheel is bolted to the crankshaft, so it always turns with the engine. "
               "Next comes the clutch disc, with friction lining on both faces, splined to the gearbox shaft."),
    ("clamp",  "Then the pressure plate, and behind it, a dished diaphragm spring. With your foot off the pedal, "
               "that spring squeezes the disc against the flywheel. Engine and gearbox turn as one."),
    ("rehook", "So if the spring does all the work, what's the pedal for?"),
    ("key",    "Undoing it. The release bearing presses the spring's fingers in. The spring pivots like a lever, "
               "and the pressure plate backs off, only about two millimeters. That's enough. The disc spins free."),
    ("bite",   "Let the pedal up slowly, and the plate clamps back on. Halfway, the disc slips while it catches up. "
               "That's the bite point, and that slipping heat is what wears a clutch out."),
    ("outro",  "Your foot never connects the engine. The spring holds on. Your foot lets go. That's the clutch."),
]
GAPS = {"what": 0.15, "parts": 0.2, "clamp": 0.2, "rehook": 0.25, "key": 0.3, "bite": 0.3, "outro": 0.3}
SAY = {}
YT_DROP = ["what", "bite"]

META = {
    "title": "How a clutch works: what your foot actually pulls apart #cars #manual #clutch",
    "description": (
        "A car clutch is held together by a spring, not by your foot. The flywheel is bolted to the crankshaft. "
        "The clutch disc, with friction lining on both faces, slides on the splines of the gearbox input shaft. "
        "The pressure plate and its dished diaphragm spring clamp the disc against the flywheel, so engine and "
        "gearbox turn together whenever the pedal is up.\n\n"
        "Pressing the pedal pushes the release bearing into the diaphragm spring's fingers. The spring acts as a "
        "lever (about 4:1 in a typical LuK design), so roughly 8 mm of travel at the fingers lifts the pressure "
        "plate about 2 mm, and the disc spins free. Letting the pedal up re-clamps the disc; while it slips at the "
        "bite point the speed difference becomes heat, which is what wears the lining. Simplified illustration, "
        "animation slowed, sounds synthesized.\n\n"
        "Did you learn to drive stick, and how long did your first clutch last?"
    ),
    "tags": ["how a clutch works", "clutch", "car clutch", "clutch explained", "manual transmission",
             "pressure plate", "diaphragm spring", "clutch disc", "bite point", "stick shift", "how cars work",
             "engineering"],
    "first_comment": "Next: how a differential handles every corner, how oil reaches every part of your engine, "
                     "or how disc brakes multiply your foot? Vote below",
    "tiktok_caption": "How a clutch works: a spring holds your engine to the gearbox, your foot only pulls it apart "
                      "#clutch #manual #stickshift #carsoftiktok #howitworks",
    "sources": [
        "https://us.haynes.com/blogs/tips-tutorials/anatomy-your-cars-clutch",
        "https://x-engineer.org/automotive-engineering/drivetrain/coupling-devices/how-a-clutch-works/",
        "https://media-aftermarket.schaeffler.com/_storage/asset/248459/storage/master",
        "https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/symposia_1/downloads_11/2_Self_Adjusting_Clutch_1.pdf",
    ],
}
