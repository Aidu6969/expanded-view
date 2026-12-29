"""Episode: how a limited slip differential actually works. See research.md for every fact.
Open loop: "Everyone says a limited slip sends power to the wheel with grip. But it can't tell which wheel has grip."
is paid off in the key beat ("It doesn't. It feels slip.": the clutch plates only resist a SPEED DIFFERENCE, and that
friction hands torque to the slower wheel). Re-hook: "So if it can't see grip, how does it pick a wheel?" Second idea:
ramps add clamping with throttle. Third: the catch, in a corner the slower wheel is the inside one (understeer).
Different structure from the last five (radial airfield head-on + star section, garbage truck street side profile +
tailgate section, jet night takeoff into the fan + 3/4 turbofan, landing gear dusk approach + front linkage, timing
belt motorway + front schematic): a REAR VIEW of a car stuck on a snowy street at night, right rear tyre spinning on
ice and throwing snow, left tyre still; the body x-rays into a flat REAR SECTION of the axle (tyres, axles, case,
spider gears on the pin, side gears), the camera zooms in while the two clutch packs are built plate by plate
(cyan plates splined to the axle, steel plates eared to the case, preload springs), plate marks scroll at their own
speeds so slip and heat show, LEFT / CASE / RIGHT speed tiles + TORQUE bars obey the clutch-LSD rule (slow wheel gets
ice torque + clutch torque), a ramp inset for throttle lock, and a top-down corner with understeer."""
from ev.gfx import INK, RED

SLUG = "limited-slip"
TOPIC = "LIMITED SLIP"
SERIES = ("HOW IT WORKS", 21)
SUBTITLE = ["Clutches resist one wheel outrunning", "the other, and feed torque to the slower one."]
PUNCH = ("DOESN'T FIND GRIP.", "FIGHTS SLIP.")
HOOK_TITLE = [[("HOW A ", INK), ("LIMITED SLIP", RED)], [("DIFF ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "doesn't")
TOPIC_WORD = ("outro", "limited")

LINES = [
    ("hook",    "One wheel on ice, and your car goes nowhere. Everyone says a limited slip sends power to the wheel "
                "with grip. But it can't even tell which wheel has grip."),
    ("what",    "Here's how a limited slip differential really works."),
    ("problem", "An open diff gives both wheels the same torque, so the good wheel only gets what the ice can hold."),
    ("parts",   "A clutch type adds a stack of plates behind each side gear. Half are locked to the axle, half to "
                "the case, and springs squeeze them together."),
    ("rehook",  "So if it can't see grip, how does it pick a wheel?"),
    ("key",     "It doesn't. It feels slip. When the ice wheel spins faster than the case, the plates rub past each "
                "other, and that friction hands torque to the slower wheel."),
    ("result",  "Here, that's the wheel with grip. So the car pulls away."),
    ("ramps",   "In many designs, ramps in the case squeeze the plates harder when you step on the gas. "
                "More throttle, more lock."),
    ("catch",   "In a corner, though, the slower wheel is the inside one. It gets the extra torque, and the nose "
                "can push wide."),
    ("outro",   "It doesn't find grip. It fights slip. That's limited slip."),
]
GAPS = {"what": 0.15, "problem": 0.15, "parts": 0.2, "rehook": 0.25, "key": 0.25, "result": 0.2, "ramps": 0.25,
        "catch": 0.3, "outro": 0.3}
SAY = {}
YT_DROP = ["what", "ramps"]

META = {
    "title": "How a limited slip differential works (it can't see grip) #cars #lsd #howitworks",
    "description": (
        "With one wheel on ice, an open differential gives both wheels the same torque, so the wheel on dry road only "
        "gets the little torque the ice can hold and the car goes nowhere. A clutch-type limited slip differential "
        "keeps the same gears and adds a clutch pack behind each side gear: half the plates are splined to the axle, "
        "half are tabbed to the case, and springs preload them.\n\n"
        "It never senses grip. The clutches only resist a difference in speed: when the ice wheel spins faster than "
        "the case, the plates slip against each other and the friction hands extra torque to the slower wheel, which "
        "on ice is the one with grip. On ramp-type units, input torque also pushes the cross pin up ramps in the case "
        "and squeezes the plates harder. The catch: in a corner the slower wheel is the inside one, so it gets the "
        "extra torque, which can cause understeer. Simplified illustration, animation slowed, sounds synthesized.\n\n"
        "Would you pick a clutch LSD, a Torsen or a welded diff for your car?"
    ),
    "tags": ["how a limited slip differential works", "limited slip differential", "lsd", "clutch type lsd",
             "open differential", "one wheel peel", "differential", "torque bias", "understeer",
             "how cars work", "drivetrain", "car facts"],
    "first_comment": "Next: planetary gears (three ways out of one gearset), how a bike derailleur jumps gears, or the "
                     "wastegate that keeps a turbo from killing the engine? Vote below",
    "tiktok_caption": "How a limited slip diff works: it can't tell which wheel has grip. It fights slip instead "
                      "#lsd #cars #carsoftiktok #howitworks #mechanic",
    "sources": [
        "https://en.wikipedia.org/wiki/Limited-slip_differential",
        "https://auto.howstuffworks.com/differential4.htm",
        "https://auto.howstuffworks.com/differential3.htm",
        "https://www.streetmachine.com.au/features/tech-how-nine-inch-limited-slip-diff-works",
        "https://www.jdpower.com/cars/shopping-guides/how-a-limited-slip-differential-works",
    ],
}
