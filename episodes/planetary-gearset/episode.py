"""Episode: how planetary gears actually work. See research.md for every fact.
Open loop: "Put an automatic in reverse. Not one gear slides, and nothing unmeshes. So how does the car go backwards?"
is paid off in the key beat (hold the CARRIER: the planets can't travel, they spin in place as idlers and push the ring
the other way: reverse). Re-hook: "So what if you hold the carrier instead?" after the low-gear demo (ring held).
Third idea: lock any two members and the set turns as one block (direct drive). Outro: clutches and bands choose.
Different structure from the last five (limited slip night snowy rear view + flat axle section, garbage truck street
side profile + tailgate section, radial airfield head-on + star section, jet night takeoff into the fan, landing gear
dusk approach): a DUSK DRIVEWAY side profile with a console selector inset (lever P -> R, reverse lamps on, the car
rolls back), the body x-rays to a long transmission section with three gearset slices (CONSTANT MESH), then one set
comes FACE-ON and fills the screen: sun, three planets, carrier, internal ring, all driven by the real planetary
kinematics (S*ws + R*wr = (S+R)*wc, teeth 30/18/66, phases meshed), HOLD lock moving from part to part, speed tiles
for SUN / CARRIER / RING, and a closing table of which part is held for each gear."""
from ev.gfx import INK, RED

SLUG = "planetary-gearset"
TOPIC = "PLANETARY GEARS"
SERIES = ("HOW IT WORKS", 22)
SUBTITLE = ["Drive one part, hold one still,", "and the third one is your output."]
PUNCH = ("SAME GEARS.", "DIFFERENT PART HELD.")
HOOK_TITLE = [[("HOW ", INK), ("PLANETARY GEARS", RED)], [("ACTUALLY WORK", INK)]]
END_WORD = ("outro", "Same")
TOPIC_WORD = ("outro", "planetary")

LINES = [
    ("hook",    "Put an automatic in reverse. Not one gear slides, and nothing unmeshes. "
                "So how does the car go backwards?"),
    ("what",    "Here's how a planetary gearset really works."),
    ("problem", "A typical automatic gets every gear, even reverse, from gearsets that never come apart."),
    ("parts",   "A sun gear sits in the middle. Planet gears roll around it on a carrier, inside a ring gear "
                "with its teeth on the inside."),
    ("rule",    "The trick is simple. Drive one part, hold one still, and the third one is your output."),
    ("low",     "Hold the ring and drive the sun. The planets walk around inside the ring and drag the carrier "
                "slowly. That's a low gear, with lots of torque."),
    ("rehook",  "So what if you hold the carrier instead?"),
    ("key",     "Now the planets can't travel. They spin in place, and the ring gets pushed the other way. "
                "That's reverse."),
    ("direct",  "Lock any two parts together, and the whole set turns as one solid block. Direct drive."),
    ("outro",   "Clutches and bands choose which part to hold. Same gears. Different part held. "
                "That's planetary gears."),
]
GAPS = {"what": 0.15, "problem": 0.15, "parts": 0.2, "rule": 0.2, "low": 0.2, "rehook": 0.25, "key": 0.25,
        "direct": 0.3, "outro": 0.3}
SAY = {}

META = {
    "title": "How planetary gears work (and how your automatic does reverse) #cars #gears #howitworks",
    "description": (
        "An automatic transmission doesn't slide gears in and out like a manual. A typical automatic gets its "
        "ratios, reverse included, from planetary gearsets that stay in constant mesh: a sun gear in the middle, "
        "planet gears on a carrier rolling around it, and a ring gear with internal teeth around them all.\n\n"
        "The rule: drive one member, hold one still, take the output from the third. Hold the ring and drive the "
        "sun, and the carrier turns slowly the same way (a reduction, the lowest ratio one simple set can give). "
        "Hold the carrier and the planets act as idlers, so the ring turns the opposite way: reverse. Lock any two "
        "members together and the set turns as one unit, 1:1 direct drive. Clutches and bands do the holding and "
        "connecting. Simplified single gearset (real transmissions combine several), animation slowed, sounds "
        "synthesized.\n\n"
        "Which automatic should we take apart next: a CVT, a dual clutch or a ten-speed?"
    ),
    "tags": ["how planetary gears work", "planetary gearset", "planetary gear", "epicyclic gearing",
             "automatic transmission", "how an automatic transmission works", "sun gear", "ring gear",
             "reverse gear", "how cars work", "drivetrain", "car facts"],
    "first_comment": "Next: how a bike derailleur jumps gears, the wastegate that keeps a turbo from killing the "
                     "engine, or how a CVT works with no gears at all? Vote below",
    "tiktok_caption": "How planetary gears work: your automatic never slides a gear, so how does it do reverse? "
                      "#cars #carsoftiktok #howitworks #mechanic #engineering",
    "sources": [
        "https://en.wikipedia.org/wiki/Epicyclic_gearing",
        "https://en.wikipedia.org/wiki/Ravigneaux_planetary_gearset",
        "https://studebaker-info.org/Tech/Txplanet.html",
        "https://oldcarmanualproject.com/manuals/trans/TTransChev1971/TTransChev197124.html",
        "https://freeasestudyguides.com/planetary-gearset-direct.html",
        "https://woodgears.ca/gear/planetary.html",
        "https://www.YourMechanic.com/article/how-an-automatic-transmission-works",
    ],
}
