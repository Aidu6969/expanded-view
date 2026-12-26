"""Episode: what happens when a timing belt breaks (interference engines). See research.md for every fact.
Open loop: "When a timing belt snaps, one engine wrecks itself in a split second. Another just stops. Why?" is paid off
in the key beat (interference: a wide-open valve reaches into space the piston needs; they share it, never at the same
time). Re-hook: "So why would anyone build an engine that can do that?" -> higher compression.
Different structure from the last five (torque converter driver's-seat POV + half-section, disc brakes night stop +
force ledger, differential top-down corner, engine oil dusk highway + bearing magnifier, clutch red light + pedal
inset): a DAYTIME SIDE-ON car on a motorway with an x-ray window on the engine where the belt visibly snaps in the
first second, then a single FRONT SCHEMATIC (cam pulley above, crank pulley below with half the teeth, belt loop,
one cylinder cut away inside the loop) with real slider-crank + cam kinematics, a SHARED SPACE band, a crank/cam
phase dial, a freeze-and-collide snap, a side-by-side free-running mini engine, and a compression squeeze card."""
from ev.gfx import INK, RED

SLUG = "timing-belt"
TOPIC = "INTERFERENCE"   # "INTERFERENCE ENGINE" is too wide for the end card at its minimum size
SERIES = ("HOW IT WORKS", 17)
SUBTITLE = ["An engine where valves and pistons share", "one space, kept apart by the timing belt."]
PUNCH = ("SAME SPACE.", "DIFFERENT TIMES.")
HOOK_TITLE = [[("WHAT HAPPENS WHEN A", INK)], [("TIMING BELT", RED), (" BREAKS", INK)]]
END_WORD = ("outro", "Same")
TOPIC_WORD = ("outro", "interference")

LINES = [
    ("hook",   "When a timing belt snaps, one engine wrecks itself in a split second. Another just stops. Why?"),
    ("what",   "Here's what's really happening inside."),
    ("belt",   "A toothed rubber belt ties your crankshaft to your camshaft, which turns at exactly half speed."),
    ("valves", "Its lobes push the valves open, and springs snap them shut, in step with the piston."),
    ("key",    "In an interference engine, a wide open valve reaches into space the piston needs. They share it, "
               "just never at the same time."),
    ("snap",   "Then the belt breaks. The cam stops, holding a valve open, but the crank keeps spinning, and the "
               "piston slams into it. Valves bend, and sometimes pistons break."),
    ("free",   "A free running engine has room to spare, even with a valve wide open, so it just stops."),
    ("rehook", "So why would anyone build an engine that can do that?"),
    ("reason", "Letting them share space shrinks the combustion chamber. That means higher compression, and more "
               "power and efficiency."),
    ("outro",  "Makers say replace the belt every sixty to a hundred thousand miles. It's all that keeps them apart. "
               "Same space, different times. That's an interference engine."),
]
GAPS = {"what": 0.15, "belt": 0.2, "valves": 0.15, "key": 0.3, "snap": 0.3, "free": 0.35, "rehook": 0.3,
        "reason": 0.25, "outro": 0.3}
SAY = {}

META = {
    "title": "What happens when a timing belt breaks? (interference engines) #cars #engine #howitworks",
    "description": (
        "A timing belt is a toothed belt that keeps the camshaft turning at exactly half crankshaft speed, so every "
        "valve opens and closes in step with its piston. In an interference engine a fully open valve reaches into "
        "space the piston travels through. They share that space, but never at the same time.\n\n"
        "If the belt breaks, the camshaft stops and can leave a valve open, while the crankshaft keeps turning on "
        "momentum, so the piston can hit the valve: bent valves and sometimes a broken piston. A free-running "
        "engine has clearance even with a valve fully open, so it just stops. Designers accept the risk because "
        "it allows a higher compression ratio. Intervals are commonly about 60,000 to 100,000+ miles: check your "
        "owner's manual. Timing chains can fail too. Simplified schematic, one valve shown, sounds synthesized.\n\n"
        "Do you know if your engine is interference or free-running?"
    ),
    "tags": ["what happens when a timing belt breaks", "timing belt", "interference engine", "timing belt broke",
             "bent valves", "non interference engine", "camshaft", "crankshaft", "how engines work",
             "car maintenance", "engineering", "car facts"],
    "first_comment": "Next: how a plane folds its landing gear away, how a jet engine makes most of its thrust "
                     "without fire, or why old planes had star-shaped engines? Vote below",
    "tiktok_caption": "What happens when a timing belt breaks: why some engines wreck themselves and others "
                      "just stop #timingbelt #cars #carsoftiktok #mechanic #howitworks",
    "sources": [
        "https://en.wikipedia.org/wiki/Interference_engine",
        "https://en.wikipedia.org/wiki/Timing_belt_(camshaft)",
        "https://www.howacarworks.com/basics/the-engine-how-the-valves-open-and-close",
        "https://jalopnik.com/heres-what-interference-engines-are-and-why-they-exist-1823935549",
        "https://www.aa1car.com/library/timing_belts_interference_engines.htm",
        "https://knowhow.napaonline.com/interference-engine-vs-non-interference-engine-types/",
    ],
}
