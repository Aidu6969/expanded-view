"""Episode: How a CVT actually works. See research.md for every fact.
Open loop: "Everyone says a CVT feels like a rubber band. But there's no rubber in there. So what's stretching?"
is paid off in the key beat (the revs stay put while the ratio slides: that IS the rubber band, nothing stretches).
Different structure from the last five: an on-ramp side view with a frozen tach next to a climbing speedometer,
x-ray into a 3/4 pair of cone pulleys with a belt whose radius changes, a stepped-gearbox sawtooth graph,
a push-belt close-up (steel blocks on bands, compression arrows), and an RPM-vs-speed graph: flat CVT line vs
gearbox sawtooth, then simulated steps."""
from ev.gfx import INK, RED

SLUG = "cvt"
TOPIC = "CVT"
SERIES = ("HOW IT WORKS", 11)
SUBTITLE = ["No gears. Two cone pulleys", "and a steel belt that pushes"]
PUNCH = ("SQUEEZE. SLIDE.", "HOLD.")
HOOK_TITLE = [[("HOW A ", INK), ("CVT", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "Squeeze,")
TOPIC_WORD = ("outro", "CVT.")

LINES = [
    ("hook",    "Everyone says a CVT feels like a rubber band. But there's no rubber in there. "
                "So what's stretching?"),
    ("what",    "Here's what's really going on when you floor it."),
    ("problem", "Your engine has a sweet spot, a narrow range of RPM where it makes its best power. "
                "A normal gearbox jumps between fixed gears, so the revs keep falling out of it."),
    ("parts",   "A continuously variable transmission throws out the gears. Instead, two pulleys, "
                "each made of two steel cones, joined by a steel belt."),
    ("how",     "Hydraulic pressure squeezes one pulley's cones together, and the belt rides higher, on a bigger "
                "circle. The other pulley spreads, and the belt sinks. No shift at all."),
    ("rehook",  "And this belt doesn't pull. It pushes. Hundreds of steel blocks on thin steel bands, "
                "shoving each other around."),
    ("key",     "Now floor it. The computer parks the engine at its power peak, and just slides the ratio "
                "as you speed up. The revs stay put while the car catches up."),
    ("result",  "That's the rubber band. Nothing stretches. The ratio never stops changing. "
                "Which is why some CVTs now fake gear shifts, just to feel normal."),
    ("outro",   "Squeeze, slide, hold. That's the CVT."),
]
GAPS = {"what": 0.15, "problem": 0.2, "parts": 0.2, "how": 0.2, "rehook": 0.25, "key": 0.25,
        "result": 0.2, "outro": 0.25}
SAY = {}

META = {
    "title": "Why CVTs feel like a rubber band (how a CVT works) #cars #cvt #howitworks",
    "description": (
        "A CVT (continuously variable transmission) has no fixed gears. Instead it uses two pulleys, each made of two "
        "cone-shaped steel halves, linked by a steel belt. Hydraulic pressure squeezes one pulley's cones together so "
        "the belt rides on a bigger circle, while the other pulley spreads and the belt sinks, so the ratio changes "
        "smoothly with no shift.\n\n"
        "In a push-belt CVT the belt is hundreds of steel elements threaded on thin steel bands, and it transmits "
        "power by pushing (some CVTs use a chain instead). Floor it and the computer can hold the engine near its "
        "power peak while the ratio slides: the revs stay put as the car catches up. That's the 'rubber band' feel, "
        "and why some CVTs now simulate gear shifts. Animation simplified and slowed.\n\n"
        "Do you like how a CVT drives, or do you want real gears?"
    ),
    "tags": ["cvt", "how a cvt works", "continuously variable transmission", "cvt transmission", "cvt rubber band",
             "push belt", "cvt pulleys", "transmission explained", "how cars work", "car facts",
             "engineering explained", "automatic transmission"],
    "first_comment": "Next up: why everyone LS swaps everything, why Audi's five-cylinder warbles, or how a 2-litre "
                     "Honda revved to nine thousand? Vote below",
    "tiktok_caption": "How a CVT works: no gears, two cone pulleys and a steel belt that pushes. That's the rubber band feel #cvt #cartok #transmission #howitworks #cars",
    "sources": [
        "https://en.wikipedia.org/wiki/Continuously_variable_transmission",
        "https://auto.howstuffworks.com/cvt.htm",
        "https://global.honda/innovation/technology/automobile/CVT-picturebook.html",
        "https://www.bosch-mobility.com/en/solutions/transmission-technology/pushbelt",
        "https://patents.google.com/patent/US4080841",
        "https://www.motor1.com/news/814846/what-actually-makes-the-cvt-so-bad/",
        "https://360.lubrizol.com/2015/CVTs-Part-1-Principles-and-Types",
    ],
}
