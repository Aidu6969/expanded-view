"""Episode: how a dual-clutch transmission actually works. See research.md for every fact.
Open loop: "the next gear lands in about the time it takes to blink. So how does a gearbox shift that fast?" is paid
off in the key beat (the next gear is ALREADY locked in on the idle half; a shift is just one clutch letting go while
the other grabs). Re-hook: "So what's the idle half doing?".
Different structure from the last five (wastegate daytime driver's-eye on-ramp + flat cutaway, derailleur sunrise
side profile, planetary dusk driveway + face-on gearset, limited slip night snowy rear view, garbage truck street
side): a NIGHT RACE-TRACK HEAD-ON chase view with a steering-wheel paddle inset and a live PUSH (drive force) trace
that never dips at the shift (ghost manual trace drops to zero), an x-ray dive into the gearbox, then a 3/4 OBLIQUE
gear train in colour-coded halves (odd = cyan, even = violet) with two clutch discs, nested input shafts, collars,
real tooth-count kinematics and a red power path that jumps halves at the clutch swap.
"""
from ev.gfx import INK, RED

SLUG = "dual-clutch"
TOPIC = "DUAL CLUTCH"
SERIES = ("HOW IT WORKS", 25)
SUBTITLE = ["Two half-gearboxes, two clutches:", "one drives while the other waits"]
PUNCH = ("THE NEXT GEAR IS", "ALREADY IN.")
HOOK_TITLE = [[("HOW A ", INK), ("DUAL CLUTCH", RED)], [("GEARBOX ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "the", 1)        # "The next gear is already in."
TOPIC_WORD = ("outro", "dual")

LINES = [
    ("hook",    "Pull the paddle in a dual clutch car, and the next gear lands in about the time it takes to blink. "
                "So how does a gearbox shift that fast?"),
    ("what",    "Here's how a dual clutch transmission really works."),
    ("problem", "In a manual, every shift cuts the power. Clutch open, change gear, clutch closed. For a moment, the "
                "car stops pushing."),
    ("parts",   "This gearbox is really two in one. Two input shafts, one inside the other. One carries the odd gears, "
                "one the even gears, and each has its own clutch."),
    ("how",     "In first, the odd clutch is closed and drives the car. The even clutch is open, so its shaft just "
                "spins along."),
    ("rehook",  "So what's the idle half doing?"),
    ("key",     "Getting ready. Second gear is already locked in. To shift, one clutch lets go while the other grabs, "
                "at the same moment. The power never stops."),
    ("next",    "Then it lines up third. But hit the brakes for a sudden downshift, and it has to swap the waiting "
                "gear first. That shift takes longer."),
    ("outro",   "One half drives, the other gets ready. The next gear is already in. That's a dual clutch."),
]
GAPS = {"what": 0.15, "problem": 0.15, "parts": 0.2, "how": 0.2, "rehook": 0.25, "key": 0.25, "next": 0.25,
        "outro": 0.3}
SAY = {}
YT_DROP = ["next"]   # 44th episode (even): YouTube gets the tighter cut

META = {
    "title": "How a dual clutch transmission works (the next gear is already in) #cars #dct #howitworks",
    "description": (
        "A dual-clutch transmission is two half-gearboxes in one case. The odd gears sit on one input shaft and the "
        "even gears on a hollow input shaft around it, and each shaft has its own clutch. While one clutch drives the "
        "car, the computer has already locked the next gear in on the other half. A shift is one clutch letting go "
        "while the other grabs, so the power to the wheels never stops. Published shift times run from about 40 to "
        "150 milliseconds, roughly the length of a blink.\n\n"
        "The catch: it can only wait with one gear on the idle half. A sudden downshift the computer didn't expect "
        "means swapping the waiting gear first, so that shift takes longer. Simplified four-speed layout with dry "
        "clutches side by side, animation slowed, sounds synthesized. The idea dates to Adolphe Kégresse in 1939; "
        "the first series-production car with one was the 2003 VW Golf R32.\n\n"
        "Dual clutch or a proper manual: which would you pick?"
    ),
    "tags": ["how a dual clutch transmission works", "dual clutch transmission", "dct", "dsg", "pdk",
             "dual clutch gearbox", "how a dsg works", "paddle shifters", "transmission explained", "how cars work",
             "car mechanics", "engineering explained"],
    "first_comment": "Next: how a motorcycle sequential gearbox clicks through gears, how an intercooler cools boost, "
                     "or how a CVT shifts with no gears at all? Vote below",
    "tiktok_caption": "How a dual clutch transmission works: the next gear is in before you finish a blink. Here's "
                      "the trick #dct #cars #carsoftiktok #howitworks #dsg",
    "sources": [
        "https://en.wikipedia.org/wiki/Dual-clutch_transmission",
        "https://en.wikipedia.org/wiki/Direct-shift_gearbox",
        "https://www.howstuffworks.com/dual-clutch-transmission.htm",
        "https://en.wikipedia.org/wiki/Shift_time",
        "https://www.torque.com.sg/features/dual-clutch-why-downshifts-slower",
        "https://bionumbers.hms.harvard.edu/bionumber.aspx?id=100706",
    ],
}
