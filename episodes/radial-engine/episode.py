"""Episode: how a radial engine actually works, and why every row has an odd number of cylinders. See research.md.
Open loop: "Count the cylinders on an old radial airplane engine. Five, seven, nine. Never eight. Why always odd?"
is paid off in the key beat (a four-stroke radial fires every other cylinder; skip-one lands on every cylinder,
evenly spaced over two turns, only when the count is odd; with eight the gaps come out uneven).
Re-hook: "So which cylinder fires next?"
Different structure from the last five (jet engine night takeoff into the fan + 3D camera swing, landing gear dusk
approach + 2D linkage, timing belt motorway x-ray, torque converter driver POV, disc brakes night stop): a SUNRISE
GRASS AIRFIELD with a vintage-style radial plane HEAD-ON; the engine counts itself (5 -> 7 -> 9 -> 8 crossed out),
then the nose goes x-ray into a front section of a nine-cylinder radial with real master/link-rod kinematics, a
firing sequence keyed to the spoken numbers, a skip-one star polygon {9/2} vs the 8-cylinder squares, and an
uneven-gap timeline."""
from ev.gfx import INK, RED

SLUG = "radial-engine"
TOPIC = "RADIAL ENGINE"
SERIES = ("LEGENDARY ENGINES", 14)
SUBTITLE = ["Cylinders in a star around one crank pin,", "firing every other one."]
PUNCH = ("SKIP ONE.", "HIT THEM ALL.")
HOOK_TITLE = [[("WHY ", INK), ("RADIAL ENGINES", RED)], [("HAVE ODD CYLINDERS", INK)]]
END_WORD = ("outro", "skip")
TOPIC_WORD = ("outro", "radial")

LINES = [
    ("hook",   "Count the cylinders on an old radial airplane engine. Five, seven, nine. Never eight. Why always odd?"),
    ("what",   "Here's what's really going on in there."),
    ("star",   "Every cylinder sits in a ring around one short crankshaft, right out in the wind, so air alone "
               "keeps them cool."),
    ("pin",    "But that crankshaft has just one crank pin, and nine connecting rods can't all fit on it."),
    ("master", "So one master rod rides on the pin. The other eight link rods are pinned around its big end."),
    ("stroke", "Each cylinder is a four stroke. Intake, squeeze, bang, exhaust. So it only fires once every two turns of "
               "the crank."),
    ("rehook", "So which cylinder fires next?"),
    ("order",  "Not its neighbour. It skips one. One, three, five, seven, nine, then two, four, six, eight."),
    ("key",    "With an odd number, skipping one lands on every cylinder, every eighty degrees of crank, over two turns. Try it "
               "with eight, and the gaps come out uneven."),
    ("outro",  "Bigger engines just stack two odd rows, like the eighteen cylinder Double Wasp in the Corsair. Skip one. Hit them "
               "all. That's the radial engine."),
]
GAPS = {"what": 0.15, "star": 0.2, "pin": 0.2, "master": 0.2, "stroke": 0.2, "rehook": 0.3, "order": 0.2,
        "key": 0.3, "outro": 0.3}
SAY = {}
YT_DROP = ["what"]

META = {
    "title": "Why radial engines always have an odd number of cylinders #aviation #engine #howitworks",
    "description": (
        "A radial engine puts its cylinders in a ring around one short crankshaft, so every cylinder sits in the "
        "airstream and air alone cools it. The crankshaft has a single crank pin. One master rod rides on that pin, "
        "and the other cylinders' link rods are pinned to the big end of the master rod.\n\n"
        "Each cylinder is a four-stroke, so it fires once every two turns of the crank. A single-row radial fires "
        "every other cylinder: a nine-cylinder fires 1-3-5-7-9-2-4-6-8. With an odd number, skipping one reaches "
        "every cylinder with equal gaps over two turns; with an even number the firing can't be equally spaced. "
        "Bigger radials stack two odd rows, like the 18-cylinder Pratt & Whitney R-2800 Double Wasp. Simplified "
        "animation, slowed, sounds synthesized.\n\n"
        "Which radial-powered plane would you want to hear start up?"
    ),
    "tags": ["radial engine", "how a radial engine works", "why radial engines have odd cylinders",
             "radial engine firing order", "master rod", "aircraft engine", "aviation", "warbird", "R-2800",
             "engineering", "avgeek"],
    "first_comment": "Next: how a limited slip differential stops one-wheel peel, how planetary gears give an "
                     "automatic three ratios, or how a wastegate saves a turbo engine? Vote below",
    "tiktok_caption": "Why radial engines always have an odd number of cylinders. Count them: 5, 7, 9, never 8 "
                      "#aviation #avgeek #radialengine #engine #howitworks",
    "sources": [
        "https://en.wikipedia.org/wiki/Radial_engine",
        "https://www.aircraftsystemstech.com/p/firingorder-firing-order-of-engine-is.html",
        "https://en.wikipedia.org/wiki/Connecting_rod",
        "https://boldmethod.com/learn-to-fly/aircraft-systems/radial-engine",
        "https://en.wikipedia.org/wiki/Pratt_%26_Whitney_R-2800_Double_Wasp",
    ],
}
