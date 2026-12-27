"""Episode: how a jet engine (high-bypass turbofan) actually works. See research.md.
Open loop: "Most of the thrust from a jet engine never goes anywhere near the fire. So what's actually pushing the
plane?" is paid off in the key beat (the cold bypass air from the fan makes most of the thrust; the fire only turns
the turbines that spin the fan). Re-hook: "So why send most of the air around the fire?"
Different structure from the last five (landing gear dusk approach side-on + 2D front linkage, timing belt motorway
x-ray, torque converter driver POV + half-section, disc brakes night stop, differential top-down): a NIGHT TAKEOFF
ROLL seen from just ahead of the wing, looking into the spinning fan of the engine, which goes x-ray; the camera then
swings round the SAME 3D model into a long 3/4 side view (glass nacelle and core, fan, booster, HP compressor,
combustor, HP + LP turbines, two concentric shafts) with three particle streams (bypass, core, hot exhaust), a
pressure readout, a shaft-power pulse running forward to the fan, a 10:1 air tally and a thrust bar."""
from ev.gfx import INK, RED

SLUG = "jet-engine"
TOPIC = "TURBOFAN"
SERIES = ("HOW IT WORKS", 19)
SUBTITLE = ["The fire spins turbines. The turbines spin", "a giant fan. The fan pushes the plane."]
PUNCH = ("FIRE TURNS IT.", "AIR PUSHES IT.")
HOOK_TITLE = [[("HOW A ", INK), ("JET ENGINE", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "fire", 1)
TOPIC_WORD = ("outro", "turbofan")

LINES = [
    ("hook",   "Most of the thrust from a jet engine never goes anywhere near the fire. So what's actually pushing "
               "the plane?"),
    ("what",   "Here's how a jet engine really works."),
    ("fan",    "Up front is a giant fan. It swallows a huge amount of air, and splits it into two paths."),
    ("core",   "A small share goes into the core. Rows of compressor blades squeeze it to around forty times the "
               "pressure outside."),
    ("burn",   "Fuel sprays in and burns. The hot gas blasts out through the turbines and spins them."),
    ("shafts", "The first turbine drives the compressor. The rear turbine turns a long inner shaft that runs all "
               "the way forward to the fan."),
    ("rehook", "So why send most of the air around the fire?"),
    ("bypass", "That outer stream is the bypass air. On the newest airliner engines, about ten times more air goes "
               "around the core than through it."),
    ("key",    "And that cold air makes most of the thrust. Pushing a lot of air a little faster wastes far less "
               "fuel than pushing a little air very fast. It's quieter too."),
    ("outro",  "So the fire only spins the fan. Fire turns it. Air pushes it. That's the turbofan."),
]
GAPS = {"what": 0.15, "fan": 0.2, "core": 0.2, "burn": 0.2, "shafts": 0.2, "rehook": 0.3, "bypass": 0.25,
        "key": 0.3, "outro": 0.3}
SAY = {}

META = {
    "title": "How a jet engine works: most of the thrust never touches fire #aviation #jetengine #howitworks",
    "description": (
        "A modern airliner engine is a turbofan. The giant fan up front swallows air and splits it in two. A small "
        "share goes into the core, where rows of compressor blades squeeze it (to about 40 times outside pressure on "
        "an engine like the CFM LEAP), fuel burns in the combustor, and the hot gas spins the turbines. The first "
        "turbine drives the compressor; the rear turbine turns a long inner shaft that runs forward to the fan.\n\n"
        "The rest of the air, the bypass stream, goes around the core: about 10 to 12 times as much on the newest "
        "engines. That cold air makes most of the thrust (a GE Aerospace chief engineer puts it at about 90 percent). "
        "Moving lots of air a little faster wastes less fuel than moving a little air very fast, and it is quieter. "
        "Simplified animation, not to scale, stage counts reduced, sounds synthesized.\n\n"
        "Did you know the fan does most of the pushing?"
    ),
    "tags": ["how a jet engine works", "jet engine", "turbofan", "how a turbofan works", "bypass ratio",
             "jet engine explained", "aviation", "how planes work", "airliner engine", "engineering", "avgeek"],
    "first_comment": "Next: why old planes had star-shaped radial engines, how a limited slip differential stops "
                     "one-wheel peel, or how a wastegate saves a turbo engine? Vote below",
    "tiktok_caption": "How a jet engine works: most of the thrust never touches the fire "
                      "#aviation #avgeek #jetengine #planes #howitworks",
    "sources": [
        "https://www.popsci.com/technology/how-does-a-jet-engine-work/",
        "https://www.grc.nasa.gov/www/K-12/airplane/aturbf.html",
        "https://en.wikipedia.org/wiki/Turbofan",
        "https://en.wikipedia.org/wiki/CFM_LEAP",
        "https://en.wikipedia.org/wiki/Propulsive_efficiency",
    ],
}
