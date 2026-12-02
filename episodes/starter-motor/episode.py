"""Episode: How a starter motor actually works. See research.md for every fact.
Open loop: "a tiny gear shoots out, bites the engine and spins it. So why doesn't the engine wreck it the moment it
fires?" is paid off in the key beat (one-way clutch: the pinion can push the engine, the engine can't push back).
Different structure from the last five: a dashboard key-turn opening, an exploded side view of the starter
(solenoid + fork + pinion) meshing with a flywheel ring gear face-on, two-job solenoid steps, a speed-trade dial
pair (motor vs engine), and a roller one-way clutch close-up that locks, then freewheels."""
from ev.gfx import INK, RED

SLUG = "starter-motor"
TOPIC = "STARTER MOTOR"
SERIES = ("HOW IT WORKS", 10)
SUBTITLE = ["A gear that grabs the engine,", "spins it, and lets go"]
PUNCH = ("BITE. SPIN.", "LET GO.")
HOOK_TITLE = [[("HOW A ", INK), ("STARTER MOTOR", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "Bite,")
TOPIC_WORD = ("outro", "starter")

LINES = [
    ("hook",    "When you start your car, a tiny gear shoots out and bites the engine. "
                "So why doesn't the engine wreck it the moment it fires?"),
    ("what",    "Here's what really happens in that one loud second."),
    ("problem", "Your engine can't start itself. It only makes power once it's already turning. "
                "So something has to spin it first."),
    ("parts",   "That's the starter motor, bolted to the engine, with a little gear on its nose called the pinion. "
                "Its target is a big toothed ring on the flywheel."),
    ("how",     "Turn the key, and a small current wakes the solenoid, an electromagnet with two jobs. "
                "First, it shoves the pinion into the ring. Then it closes heavy contacts, and hundreds of amps "
                "hit the motor."),
    ("spin",    "Tiny gear, giant ring. The motor spins thousands of RPM, the engine only around a hundred. "
                "Speed traded for muscle."),
    ("rehook",  "Then the engine fires and races toward idle. Now it's trying to spin the starter."),
    ("key",     "But the pinion sits on a one-way clutch. It can push the engine, but the engine can't push back. "
                "It just freewheels, like a bike wheel when you stop pedalling."),
    ("result",  "Let go of the key, and a spring yanks the pinion back out."),
    ("outro",   "Bite, spin, let go. That's the starter motor."),
]
GAPS = {"what": 0.15, "problem": 0.2, "parts": 0.2, "how": 0.2, "spin": 0.2, "rehook": 0.2, "key": 0.2,
        "result": 0.25, "outro": 0.25}
SAY = {}
YT_DROP = ["what", "problem", "spin"]   # 22nd episode (even): YouTube gets the tighter cut

META = {
    "title": "How a starter motor works (and why the engine can't wreck it) #cars #engine #howitworks",
    "description": (
        "Your engine can't start itself: it only makes power once it is already turning. The starter motor does that "
        "first spin. Turn the key and a small current energises the solenoid, an electromagnet with two jobs: it "
        "pushes the small pinion gear into the big ring gear on the flywheel, then closes heavy contacts so hundreds "
        "of amps reach the motor.\n\n"
        "The motor spins at thousands of rpm, but the small pinion on the large ring trades that speed for torque, "
        "turning the engine at only around a hundred rpm. When the engine fires and races toward idle, the pinion's "
        "one-way (overrunning) clutch freewheels, so the engine can't drive the starter. Let go of the key and a "
        "spring pulls the pinion back out. Animation simplified and slowed.\n\n"
        "Have you ever heard a starter grind or click instead of crank?"
    ),
    "tags": ["starter motor", "how a starter motor works", "starter solenoid", "car starter", "starter pinion",
             "flywheel ring gear", "overrunning clutch", "how cars work", "car facts", "engineering explained",
             "car won't start", "mechanic"],
    "first_comment": "Next up: how a CVT works with no gears at all, why everyone LS swaps everything, or why a "
                     "five-cylinder sounds like nothing else? Vote below",
    "tiktok_caption": "How a starter motor works: a tiny gear bites your engine, spins it, then lets go #startermotor #cartok #mechanic #howitworks #cars",
    "sources": [
        "https://en.wikipedia.org/wiki/Starter_(engine)",
        "https://en.wikipedia.org/wiki/Starter_solenoid",
        "https://en.wikipedia.org/wiki/Starter_ring_gear",
        "https://www.mahle-aftermarket.com/media/local-media-north-america/pdfs-&-thumbnails/rotating-electric/starters_alternators-design-&-function-brochure-re-1-326.pdf",
        "https://theengineeringmindset.com/starter-motor-explained/",
        "https://www.enginelabs.com/?p=38348",
    ],
}
