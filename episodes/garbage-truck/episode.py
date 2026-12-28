"""Episode: how a garbage truck's compactor actually works (rear loader). See research.md.
Open loop: "A garbage truck swallows your trash, and seconds later the back is empty again. So where did it all go?"
is paid off in the key beat (the trash is shoved into the body against a sliding wall, the ejector, that only backs
up when the pressure is high enough, so every load is crushed against a wall that pushes back).
Re-hook: "But the body is a closed box. So why doesn't it fill up after a few streets?"
Different structure from the last five (radial sunrise airfield head-on, jet night takeoff, landing gear dusk
approach, timing belt motorway x-ray, torque converter driver POV): an EARLY-MORNING RESIDENTIAL STREET in SIDE
PROFILE, a bag tossed into the hopper and gone; then a 2D side SECTION of the tailgate with real sweep-and-slide
kinematics (slide panel on an inclined rail, sweep blade pivoting on it, hopper floor an arc about the low pivot),
trash carried by the blade, a pile in the body against the ejector, a pack-pressure bar with a relief mark that lets
the ejector step forward, loose-vs-packed volume bars, and the dump (tailgate lifts, ejector pushes the load out)."""
from ev.gfx import INK, RED

SLUG = "garbage-truck"
TOPIC = "COMPACTOR"
SERIES = ("HOW IT WORKS", 20)
SUBTITLE = ["A blade crushes each load against", "a wall that only backs up under pressure."]
PUNCH = ("SQUEEZE IT IN.", "PUSH IT OUT.")
HOOK_TITLE = [[("HOW A ", INK), ("GARBAGE TRUCK", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "squeeze")
TOPIC_WORD = ("outro", "compactor")

LINES = [
    ("hook",   "A garbage truck swallows your trash, and seconds later the back is empty again. So where did it all go?"),
    ("what",   "Here's how a garbage truck actually works."),
    ("hopper", "Your bag lands in the hopper, a steel trough at the back. Above it hang two hydraulic panels, "
               "hinged together."),
    ("cycle",  "First, the blade swings up and back, over the trash. Then the whole panel slides down behind it."),
    ("sweep",  "Now the blade sweeps forward, scooping out the hopper, and its pointed edge breaks up anything bulky."),
    ("pack",   "Then the panel slides up, shoving it all into the body, against the trash already in there."),
    ("rehook", "But the body is a closed box. So why doesn't it fill up after a few streets?"),
    ("wall",   "Because the far end of the pile is a sliding wall, called the ejector."),
    ("key",    "It only backs up when the pressure gets high enough. So every load is crushed against a wall that "
               "pushes back, down to half its loose volume or less."),
    ("dump",   "At the landfill, the tailgate lifts, and that same wall pushes the whole load out."),
    ("outro",  "The first truck compactor, back in nineteen thirty eight, doubled what a truck could carry. Squeeze it in. Push it out. That's the compactor."),
]
GAPS = {"what": 0.15, "hopper": 0.2, "cycle": 0.2, "sweep": 0.2, "pack": 0.2, "rehook": 0.3, "wall": 0.2,
        "key": 0.2, "dump": 0.3, "outro": 0.3}
SAY = {}
YT_DROP = []

META = {
    "title": "How a garbage truck actually works (where does the trash go?) #garbagetruck #howitworks #trucks",
    "description": (
        "A rear-loader garbage truck has a hopper at the back. Two hydraulic panels hinged together work it: the "
        "blade swings up and back, the panel slides down behind the trash, the blade sweeps it out of the hopper, "
        "and the panel slides up, forcing the fresh trash into the body against the trash already there.\n\n"
        "The far end of the pile is the ejector panel. It starts near the back and only moves toward the front "
        "when the packing pressure gets high, so every load is crushed against a wall that pushes back. In-truck "
        "compaction roughly halves the volume of curbside trash, often more. At the landfill the tailgate lifts and "
        "the ejector pushes the load out. Simplified animation, sounds synthesized.\n\n"
        "Which truck should we take apart next?"
    ),
    "tags": ["how a garbage truck works", "garbage truck", "rear loader", "trash compactor truck",
             "garbage truck compactor", "refuse truck", "ejector panel", "hydraulics", "how it works", "trucks",
             "engineering"],
    "first_comment": "Next: how a limited slip differential stops one-wheel peel, how planetary gears give an "
                     "automatic its ratios, or how a bike derailleur shifts? Vote below",
    "tiktok_caption": "How a garbage truck actually works: where does your trash go after the hopper? "
                      "#garbagetruck #trucks #howitworks #engineering #hydraulics",
    "sources": [
        "https://en.wikipedia.org/wiki/Garbage_truck",
        "https://patents.google.com/patent/US6398478",
        "https://www.heil.com/wp-content/uploads/2021/09/DuraPack-5000-brochure-2025.pdf",
        "https://www.stormwater.com/bmps/article/13004788/the-workhorses-of-waste",
    ],
}
