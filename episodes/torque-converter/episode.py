"""Episode: how a torque converter actually works. See research.md for every fact.
Open loop: "Your car's in drive, the engine's running, and you're not moving. So why doesn't it stall?" is paid off in
the key beat (no solid link: at idle the impeller only nudges the turbine through the fluid, the brake holds the
turbine still while the engine keeps churning). Re-hook: "But pulling away, the turbine twists harder than your engine
does. How?" -> the stator.
Different structure from the last five (disc brakes side-on night stop + force ledger, differential top-down corner,
engine oil dusk highway + bearing magnifier, clutch red light + pedal inset, Hellcat street + spectrum): a DRIVER'S-SEAT
POV (windshield, car ahead, idling tach, P R N D selector) that x-rays into a flat HALF-SECTION of the converter with
fluid circulating round the torus (speed = impeller minus turbine slip), live ENGINE / TURBINE rpm tiles with spinning
fin icons, then an UNROLLED BLADE STRIP (turbine, stator, impeller rows moving at their own speeds) where the stator
flips the backward jet, then freewheels; lock-up clutch clamps in the section."""
from ev.gfx import INK, RED

SLUG = "torque-converter"
TOPIC = "TORQUE CONVERTER"
SERIES = ("HOW IT WORKS", 16)
SUBTITLE = ["A fan of fluid between your engine", "and your gearbox, with a stator in the middle."]
PUNCH = ("IT'S NOT HOLDING YOUR WHEELS.", "IT'S THROWING FLUID AT THEM.")
HOOK_TITLE = [[("HOW A ", INK), ("TORQUE CONVERTER", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "Stopped")
TOPIC_WORD = ("outro", "converter.")

LINES = [
    ("hook",    "Your car's in drive, the engine's running, and you're not moving. So why doesn't it stall?"),
    ("what",    "Here's what's really sitting between your engine and your wheels."),
    ("parts",   "Your engine spins a sealed drum full of fluid. Fins inside it, the impeller, fling that fluid "
                "outward, like a fan."),
    ("turbine", "It slams into a second set of fins, the turbine, which turns your gearbox. The two never touch."),
    ("key",     "At idle, the impeller spins slowly, so the fluid only nudges the turbine. Your brake easily holds "
                "it, while the engine keeps churning. Press the gas, and the push gets strong enough to move you."),
    ("rehook",  "But pulling away, the turbine twists harder than your engine does. How?"),
    ("stator",  "Fluid leaving the turbine flows backwards, against the engine. A third wheel in the middle, the "
                "stator, turns it around, so it adds to the impeller's push."),
    ("result",  "That can roughly double the engine's torque at launch. At speed, the stator freewheels, and it "
                "all spins together."),
    ("lockup",  "Then a lock up clutch locks the two halves, so almost nothing is lost to slip."),
    ("outro",   "Stopped in drive, your engine isn't holding your wheels. It's throwing fluid at them. That's the "
                "torque converter."),
]
GAPS = {"what": 0.15, "parts": 0.2, "turbine": 0.15, "key": 0.3, "rehook": 0.3, "stator": 0.25, "result": 0.25,
        "lockup": 0.25, "outro": 0.3}
SAY = {}
# 34th episode (even): the YouTube cut drops two nice-to-have beats; TikTok gets the full video.
YT_DROP = ["what", "lockup"]

META = {
    "title": "How a torque converter works: why your automatic doesn't stall #cars #automatic #howitworks",
    "description": (
        "Stopped in drive, an automatic's engine has no solid connection to the wheels. The engine spins the "
        "torque converter's housing, and fins inside it, the impeller, fling transmission fluid outward into a "
        "second set of fins, the turbine, which turns the gearbox. At idle the fluid only nudges the turbine, so "
        "light brake pressure holds the car while the engine keeps running. More throttle pumps more fluid and "
        "the car moves.\n\n"
        "Fluid leaving the turbine flows against the engine's rotation. The stator, on a one-way clutch, almost "
        "reverses it so it helps the impeller, which multiplies torque: typically about 1.8 to 2.5 times at stall in "
        "cars. Near cruising speed the stator freewheels and everything turns roughly as a unit, and a lock-up "
        "clutch joins the two halves so there is virtually no slip. Simplified illustration, numbers on screen "
        "are illustrative, sounds synthesized.\n\n"
        "Did you know your car was throwing fluid at its own gearbox?"
    ),
    "tags": ["how a torque converter works", "torque converter", "automatic transmission", "how automatic "
             "transmission works", "stator", "impeller", "turbine", "lock up clutch", "fluid coupling",
             "how cars work", "engineering", "car facts"],
    "first_comment": "Next: why a snapped timing belt can wreck an engine, how a plane folds its landing gear away, or "
                     "how a jet engine makes most of its thrust without fire? Vote below",
    "tiktok_caption": "How a torque converter works: why your automatic sits in drive without stalling "
                      "#torqueconverter #cars #carsoftiktok #howitworks #mechanic",
    "sources": [
        "https://auto.howstuffworks.com/torque-converter.htm",
        "https://en.wikipedia.org/wiki/Torque_converter",
        "https://www.aa1car.com/library/torque_converters.htm",
        "https://www.grassrootsmotorsports.com/articles/learning-about-torque-converters",
        "https://www.thedrive.com/cars-101/36812/torque-converter",
    ],
}
