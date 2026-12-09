"""Episode: how a differential actually works. See research.md for every fact.
Open loop: "Every corner you take, your outside wheels roll farther than your inside wheels. Same engine, same axle. So
why don't they fight each other?" is paid off in the key beat (the inside wheel holds its side gear back, the spider
gears start spinning on their pin and push the outside gear ahead by the same amount; carrier = average). Re-hook: "So
what changes in a corner?" Second idea: equal torque, so one wheel on ice takes all the speed.
Different structure from the last five (engine oil dusk highway + bearing magnifier, clutch red light + pedal inset,
Hellcat street + spectrum, 787B night straight + oscilloscope, W16 launch + turbo dials): a TOP-DOWN aerial view of a
car taking a 90-degree corner at night with glowing rear-wheel trails and live distance counters (+2.5 M), x-ray of the
rear axle, then a 3/4 diff assembly built gear by gear (pinion, ring gear, carrier, spiders on the pin, side gears,
axles to two tyres), live LEFT / CARRIER / RIGHT speed bars obeying the average rule, and an ice patch with equal
TORQUE bars."""
from ev.gfx import INK, RED

SLUG = "differential"
TOPIC = "THE DIFFERENTIAL"
SERIES = ("HOW IT WORKS", 14)
SUBTITLE = ["Lets your wheels turn at different", "speeds, with the same torque on each."]
PUNCH = ("SAME TORQUE.", "ANY SPEED.")
HOOK_TITLE = [[("HOW A ", INK), ("DIFFERENTIAL", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "Same")
TOPIC_WORD = ("outro", "differential.")

LINES = [
    ("hook",     "Every corner, your outside wheels roll farther than your inside wheels. "
                 "Same engine, same axle. So why don't they fight?"),
    ("what",     "Here's how a differential really works."),
    ("dist",     "In a ninety degree turn, a sedan's outside rear wheel rolls about two and a half meters farther, "
                 "however tight the corner."),
    ("parts",    "The driveshaft spins a small pinion, which turns a big ring gear, bolted to a case called the "
                 "carrier. Inside, two spider gears sit on a pin, meshed with two side gears, one on each axle."),
    ("straight", "Driving straight, it all turns as one block. The spider gears just ride along."),
    ("rehook",   "So what changes in a corner?"),
    ("key",      "The inside wheel slows and holds its side gear back. So the spider gears spin on their pin, "
                 "and push the outside gear ahead by the same amount. The carrier always turns at the average of "
                 "the two."),
    ("weak",     "The catch: both wheels always get the same torque. Put one on ice, and it spins at twice the "
                 "carrier's speed, while the other sits still, getting only the tiny torque the ice can hold."),
    ("outro",    "That's one wheel peel, and why limited slip exists. Same torque, any speed. "
                 "That's the differential."),
]
GAPS = {"what": 0.15, "dist": 0.15, "parts": 0.2, "straight": 0.2, "rehook": 0.25, "key": 0.3, "weak": 0.3,
        "outro": 0.3}
SAY = {}
YT_DROP = ["what", "dist"]

META = {
    "title": "How a differential works: why your wheels don't fight in corners #cars #differential #howitworks",
    "description": (
        "In every corner your outside wheels roll farther than the inside ones. The two arcs differ by the track "
        "width, so in a 90-degree turn a midsize sedan's outside rear wheel (1.6 m track) rolls about 2.5 m farther, "
        "however tight the corner. The differential lets the two wheels turn at different speeds while the engine "
        "drives both.\n\n"
        "The driveshaft turns a small pinion, the pinion turns the ring gear, and the ring gear is bolted to the "
        "carrier. Inside, spider gears on a pin mesh with two side gears splined to the axles. Driving straight, it "
        "all turns as one and the spiders never spin. In a corner the inside wheel slows, the spiders spin on their "
        "pin and the outside wheel speeds up by the same amount: the carrier always turns at the average of the two "
        "wheels. An open differential always gives both wheels the same torque, so with one wheel on ice that wheel "
        "spins at twice carrier speed and the other gets only the little torque the ice can take. That's what "
        "limited-slip differentials fix. Simplified illustration, animation slowed, sounds synthesized.\n\n"
        "Have you ever been stuck with one wheel spinning?"
    ),
    "tags": ["how a differential works", "differential", "open differential", "car differential",
             "spider gears", "ring and pinion", "one wheel peel", "limited slip differential",
             "how cars work", "drivetrain", "engineering", "car facts"],
    "first_comment": "Next: limited slip, the fix for one-wheel peel, how disc brakes multiply your foot, or how a "
                     "torque converter lets an automatic sit still in drive? Vote below",
    "tiktok_caption": "How a differential works: in every turn your outside wheel rolls 2.5 m farther. Here's the trick "
                      "#differential #cars #carsoftiktok #howitworks #mechanic",
    "sources": [
        "https://auto.howstuffworks.com/differential2.htm",
        "https://auto.howstuffworks.com/differential3.htm",
        "https://engineerfix.com/how-does-an-open-differential-work/",
        "https://en.wikipedia-on-ipfs.org/wiki/Differential_(mechanical_device)",
        "https://www.carexpert.com.au/toyota/camry/2025/dimensions",
    ],
}
