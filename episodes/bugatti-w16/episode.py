"""Episode: how Bugatti's W16 works, and why it pulls away on only two of its four turbos. See research.md.
Open loop: "A Bugatti Chiron has sixteen cylinders and four turbos. So why does it pull away on just two of them?" is paid
off in the key beat (below about 3,800 rpm the exhaust valve shuts out two turbos, so all the exhaust spins the other
two and boost comes fast; then all four join in).
Different structure from the last five: a night launch hook from a traffic light with four turbo dials over the car
(two spinning, two dark), then a top-view "fold" of sixteen cylinders (one impossible row -> two zigzag VR8 banks),
a front end-view W built from a real crank model (four rows of pistons at +/-45 and +/-7.5 degrees around one crank),
a turbo schematic with exhaust flows split four ways vs two ways driven by a simple spool model, a valve that shuts
and opens on an RPM sweep, and a flat 1,600 Nm torque plateau."""
from ev.gfx import INK, RED

SLUG = "bugatti-w16"
TOPIC = "W16"
SERIES = ("LEGENDARY ENGINES", 11)
SUBTITLE = ["Sixteen cylinders, four turbos,", "two at a time"]
PUNCH = ("TWO TO LAUNCH,", "FOUR TO FLY.")
HOOK_TITLE = [[("HOW THE ", INK), ("BUGATTI W16", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "Two")
TOPIC_WORD = ("outro", "W16.")

LINES = [
    ("hook",    "A Bugatti Chiron has sixteen cylinders and four turbos. So why does it pull away on just two of them?"),
    ("what",    "Here's what's really going on inside the W16."),
    ("fold",    "Sixteen cylinders in one row would be far too long. So Bugatti folds them into two banks of eight, "
                "each zigzagged in a narrow fifteen degree V."),
    ("w",       "Then it sets those banks ninety degrees apart, on one crankshaft. From the front, four rows of "
                "cylinders make a W. Eight litres, no bigger than a V12."),
    ("turbos",  "Each bank feeds two turbochargers. Four in total, each one supplying air for around three hundred "
                "and eighty horsepower."),
    ("rehook",  "But a turbo needs exhaust to spin, and at low revs there isn't much. Split it four ways, "
                "and all four lag. So what does Bugatti do?"),
    ("key",     "Below about three thousand eight hundred RPM, a valve shuts two turbos out. All the exhaust spins "
                "the other two, so boost comes fast. Then the valve opens, and all four join in."),
    ("result",  "The result? Sixteen hundred newton metres, flat from two thousand to six thousand RPM."),
    ("outro",   "Two turbos to launch, four to fly. That's the W16."),
]
GAPS = {"what": 0.15, "fold": 0.2, "w": 0.2, "turbos": 0.25, "rehook": 0.25, "key": 0.25, "result": 0.3,
        "outro": 0.3}
SAY = {"Chiron": "shee-rohn", "W16.": "double you sixteen", "W16": "double you sixteen", "W.": "double you", "V12.": "V twelve"}

META = {
    "title": "How the Bugatti W16 actually works (and why it launches on 2 turbos) #bugatti #w16 #cars",
    "description": (
        "Bugatti's 8.0-litre W16 is two narrow VR8 banks (each a staggered 15-degree V) set 90 degrees apart on one "
        "common crankshaft: four rows of four cylinders, 64 valves, and an engine Bugatti says is no bigger than a "
        "V12. It fires every 45 degrees.\n\n"
        "It has four turbochargers, two per bank. The Chiron moves off with only two of them working; the other two "
        "are only activated at about 3,800 rpm, so the exhaust at low revs spins two turbos up quickly instead of "
        "four slowly. Bugatti quotes 1,500 PS and 1,600 Nm from 2,000 to 6,000 rpm. Animation simplified and "
        "slowed; sounds synthesized.\n\n"
        "Would you rather have the W16 or a naturally aspirated V12?"
    ),
    "tags": ["bugatti w16", "w16 engine", "how the bugatti w16 works", "bugatti chiron engine", "quad turbo",
             "sequential turbo", "w engine explained", "16 cylinder engine", "bugatti veyron engine",
             "how engines work", "car facts"],
    "first_comment": "Next up: the Mazda 787B four-rotor that screamed at Le Mans, where the Hellcat whine comes from, "
                     "or how a clutch really works? Vote below",
    "tiktok_caption": "How the Bugatti W16 works: 16 cylinders, 4 turbos, and it pulls away on just 2 "
                      "#bugatti #w16 #chiron #cartok #howitworks",
    "sources": [
        "https://newsroom.bugatti.com/press-releases/bugatti-w16-engine-the-last-of-its-kind",
        "https://newsroom.bugatti.com/press-releases/geneva-international-motor-show-2016",
        "https://en.wikipedia.org/wiki/Bugatti_W16_engine",
        "https://www.enginelabs.com/news/the-end-of-an-era-bugattis-w16-will-be-the-last-of-its-kind",
        "https://jalopnik.com/2188552/different-w-engine-types/",
        "https://jalopnik.com/the-incredible-tech-in-the-new-bugatti-chiron-the-worl-1761998342",
    ],
}
