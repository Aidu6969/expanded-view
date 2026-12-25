"""Episode: how disc brakes actually work. See research.md for every fact.
Open loop: "Your foot pushes the brake pedal with about seventy pounds. So how does that stop a two ton car?" is paid
off in the key beat (same pressure everywhere in the fluid, caliper piston four times the area -> four times the force,
~1,700 lb on the pads). Re-hook: "But fluid can't make force. So where does the rest come from?"
Different structure from the last five (differential top-down corner + gear assembly, engine oil dusk highway +
bearing magnifier, clutch red light + pedal inset, Hellcat street + spectrum, 787B night straight + oscilloscope):
a side-on night STOP at a red light with a FORCE LEDGER that counts up through the system (FOOT 70 -> ROD 434 ->
556 PSI -> CLAMP 1,750), a flat schematic force chain (pedal lever on its pivot, master cylinder, amber line,
floating caliper on a 3/4 spinning vented rotor), an AREA comparison (four small discs filling the big piston) with
travel arrows (1/4 the travel), and a heat beat with the rotor glowing and air pumping through its vanes."""
from ev.gfx import INK, RED

SLUG = "disc-brakes"
TOPIC = "DISC BRAKES"
SERIES = ("HOW IT WORKS", 15)
SUBTITLE = ["A lever, then fluid pressure on a", "bigger piston, clamps pads on the rotor."]
PUNCH = ("YOUR FOOT DOESN'T STOP IT.", "THE FLUID MULTIPLIES IT.")
HOOK_TITLE = [[("HOW ", INK), ("DISC BRAKES", RED)], [("ACTUALLY WORK", INK)]]
END_WORD = ("outro", "Your")
TOPIC_WORD = ("outro", "brakes.")

LINES = [
    ("hook",   "Your foot pushes the brake pedal with about seventy pounds. So how does that stop a two ton car?"),
    ("what",   "Here's how disc brakes really multiply your foot."),
    ("lever",  "First, the pedal is a lever, about six times longer on your side of the pivot. "
               "So seventy pounds becomes over four hundred."),
    ("parts",  "That pushes a small piston in the master cylinder, into a line full of brake fluid, which barely "
               "compresses. At the wheel, the line ends in a caliper, wrapped around a steel disc called the rotor."),
    ("rehook", "But fluid can't make force. So where does the rest come from?"),
    ("key",    "The pressure is the same everywhere in the fluid, about five hundred fifty pounds per square inch. "
               "The caliper piston has four times the area, so it pushes four times harder, clamping the pads with "
               "around seventeen hundred pounds."),
    ("trade",  "The catch: the big piston moves only a quarter as far. You trade pedal travel for force."),
    ("heat",   "Then friction turns the car's motion into heat, and vanes inside the rotor pump air through it to "
               "cool it."),
    ("boost",  "Most cars also add a brake booster, so a shorter pedal does the same job."),
    ("outro",  "Your foot doesn't stop the car. The fluid multiplies it. That's disc brakes."),
]
GAPS = {"what": 0.15, "lever": 0.2, "parts": 0.2, "rehook": 0.25, "key": 0.3, "trade": 0.3, "heat": 0.25,
        "boost": 0.25, "outro": 0.3}
SAY = {}

META = {
    "title": "How disc brakes work: how 70 lb of foot stops a two-ton car #cars #brakes #howitworks",
    "description": (
        "An average driver pushes the brake pedal with about 70 lb. In an unassisted system the pedal is a lever "
        "with a ratio around 6:1, so the pushrod gets over 400 lb. That pushes a small piston in the master "
        "cylinder into brake fluid, which barely compresses, and the pressure, about 550 psi in this example, is "
        "the same everywhere in the line.\n\n"
        "At the wheel the caliper piston has four times the area of the master-cylinder piston (2-inch vs 1-inch "
        "bore), so it pushes four times harder and clamps the pads on the rotor with around 1,700 lb. The price: it "
        "moves only a quarter as far, so you trade pedal travel for force. Friction turns the car's motion into "
        "heat, and vanes inside a vented rotor pump air through it. Most cars also add a brake booster (usually vacuum) and use a "
        "shorter pedal. Numbers from one worked example; real cars vary. Simplified illustration, sounds "
        "synthesized.\n\n"
        "Did you know your brake pedal was a lever?"
    ),
    "tags": ["how disc brakes work", "disc brakes", "how brakes work", "brake caliper", "master cylinder",
             "brake fluid", "pascal's law", "hydraulic brakes", "brake rotor", "how cars work", "engineering",
             "car facts"],
    "first_comment": "Next: limited slip, the fix for one-wheel peel, how a torque converter lets an automatic sit "
                     "still in drive, or why a snapped timing belt wrecks an engine? Vote below",
    "tiktok_caption": "How disc brakes work: your foot pushes 70 lb, the pads clamp with 1,700. Here's the trick "
                      "#brakes #cars #carsoftiktok #howitworks #mechanic",
    "sources": [
        "https://www.brakeandfrontend.com/brake-math/",
        "https://jalopnik.com/1793907506",
        "https://www.knowyourparts.com/technical-resources/brakes-and-brake-components/from-pedal-to-pads-brake-systems-explained/",
        "https://auto.howstuffworks.com/auto-parts/brakes/brake-types/disc-brake1.htm",
        "https://auto.howstuffworks.com/auto-parts/brakes/brake-calipers.htm",
    ],
}
