"""Episode: How anti-lag actually works. See research.md for every fact.
Open loop: "Rally cars bang and spit fire when the driver lifts off. It's on purpose. But why?" is paid off in the key
beat (fuel exploding in the manifold right in front of the turbine keeps it spinning). Different structure from the
last five: a side-by-side turbo-speed race (no anti-lag vs anti-lag) driven by a spool model, a firing-order x-ray
of late-burning cylinders feeding flame into the turbine, and a heat gauge for the cost."""
from ev.gfx import INK, RED

SLUG = "anti-lag"
TOPIC = "ANTI-LAG"
SERIES = ("HOW IT WORKS", 9)
SUBTITLE = ["Fuel burning in the exhaust", "to keep the turbo spinning"]
PUNCH = ("FOOT OFF THE GAS.", "THE FIRE KEEPS IT SPINNING.")
HOOK_TITLE = [[("HOW ", INK), ("ANTI-LAG", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "fire")
TOPIC_WORD = ("outro", "anti-lag.")

LINES = [
    ("hook",    "Rally cars bang and spit fire when the driver lifts off. And it's on purpose. But why?"),
    ("what",    "Here's what's really happening inside that exhaust."),
    ("problem", "Your turbo only spins because exhaust gas blows through it. Lift off for a corner, "
                "the exhaust dies down, and the turbo slows."),
    ("lag",     "Back on the gas, you wait for it to spin up again. That wait is turbo lag."),
    ("rehook",  "So how do you keep a turbo spinning when your foot is off the gas?"),
    ("how",     "Anti-lag cheats. When you lift, the computer keeps the throttle cracked open, "
                "adds extra fuel, and fires the spark really late."),
    ("key",     "So the mixture is still burning as it leaves the cylinder, and it explodes in the hot "
                "exhaust manifold, right in front of the turbine. That's the bang. And that blast keeps the "
                "turbo spinning."),
    ("result",  "Back on the throttle, the boost is already there. No lag."),
    ("cost",    "The price is heat. It's brutal on the turbo and the manifold, so most systems "
                "switch off when the engine runs too hot."),
    ("road",    "Ford's road car version is gentler. The throttle stays open, but no extra fuel, "
                "just air pumped through."),
    ("outro",   "Foot off the gas. The fire keeps it spinning. That's anti-lag."),
]
GAPS = {"what": 0.15, "problem": 0.2, "lag": 0.15, "rehook": 0.2, "how": 0.2, "key": 0.2, "result": 0.25,
        "cost": 0.2, "road": 0.2, "outro": 0.25}
SAY = {}

META = {
    "title": "Why rally cars spit fire: how anti-lag works #rally #turbo #cars",
    "description": (
        "Anti-lag keeps a turbo spinning while the driver is off the throttle. A turbo is driven by exhaust gas, so "
        "when you lift for a corner the exhaust dies down and the turbo slows; back on the gas you wait for it to "
        "spool up again. That wait is turbo lag.\n\n"
        "A rally-style anti-lag system holds the throttle slightly open, adds extra fuel and fires the spark very "
        "late. The mixture is still burning as it leaves the cylinder and combusts in the hot exhaust manifold, "
        "right in front of the turbine. That is the bang and the flames, and it keeps the turbo spinning so boost "
        "is ready the moment the throttle opens. It is hard on the turbo and manifold, so most systems switch off "
        "when the engine gets too hot. Ford's road-car version holds the throttle open but adds no extra fuel. "
        "Animation simplified and slowed.\n\n"
        "Would you put anti-lag on your own car?"
    ),
    "tags": ["anti lag", "anti-lag", "how anti lag works", "what is anti lag", "rally car flames", "turbo lag",
             "turbo", "rally", "wrc", "car facts", "how cars work", "engineering explained"],
    "first_comment": "Next up: how a CVT works with no gears, the starter motor's loudest half-second, or why everyone "
                     "LS swaps everything? Vote below",
    "tiktok_caption": "Why rally cars bang and spit fire: how anti-lag keeps the turbo spinning #antilag #rally #turbo #cartok #howitworks",
    "sources": [
        "https://en.wikipedia.org/wiki/Antilag_system",
        "https://jalopnik.com/1881362/what-casuses-turbo-lag-explained/",
        "https://www.thedrive.com/cars-101/39960/what-is-anti-lag",
        "https://www.theautopian.com/ford-anti-lag-explained",
        "https://www.hpacademy.com/forum/general-tuning-discussion/show/types-of-anti-lag/",
        "https://whichcar.com.au/features/anti-lag-turbo-systems",
    ],
}
