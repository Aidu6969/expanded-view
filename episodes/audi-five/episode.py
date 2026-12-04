"""Episode: why Audi's five-cylinder warbles. See research.md for every fact.
Open loop: "Everyone says Audi's five cylinder sounds like nothing else ... So where does that warble come from?" is
paid off in the key beat (firing order 1-2-4-5-3 hops between neighbours and distant cylinders, and the exhaust
manifold gets the pulses from near, then far: Audi's own explanation).
Different structure from the last five: a dusk gravel-rally hook with a boxy coupe sliding through dust, then a long
3/4 inline-five with five pistons driven by one crank model (pins 72 degrees apart), three "bang strips" (four / five
/ six cylinders over two crank turns), hop arcs over the cylinder heads for the firing order, an exhaust manifold
with pulses racing to the collector, a power-stroke overlap chart, and an engine-bay fit test (six / four / five)."""
from ev.gfx import INK, RED

SLUG = "audi-five"
TOPIC = "FIVE CYLINDER"
SERIES = ("LEGENDARY ENGINES", 9)
SUBTITLE = ["Firing order 1-2-4-5-3:", "a bang every 144 degrees"]
PUNCH = ("TWO AND A HALF BANGS,", "LOPSIDED ORDER.")
HOOK_TITLE = [[("WHY THE ", INK), ("FIVE CYLINDER", RED)], [("SOUNDS LIKE THAT", INK)]]
END_WORD = ("outro", "Two")
TOPIC_WORD = ("outro", "five")

LINES = [
    ("hook",    "Everyone says Audi's five cylinder sounds like nothing else. But an engine is just bangs. "
                "So where does that warble come from?"),
    ("what",    "Here's what's really going on inside an inline five."),
    ("crank",   "Five pistons share one crankshaft, and each one fires once every two turns. "
                "So there's a bang every hundred and forty four degrees."),
    ("compare", "A four cylinder bangs twice per turn. A six, three times. The five lands in between. Two and a half."),
    ("rehook",  "But in between isn't a warble. So what is?"),
    ("key",     "The firing order. One, two, four, five, three. It hops next door, then jumps across the engine, "
                "so the exhaust gets its pulses from near, then far. That lopsided rhythm is the warble."),
    ("overlap", "And each power stroke starts before the last one ends, so it's smoother than a four."),
    ("history", "Audi picked it in nineteen seventy six. A six didn't fit, and a four wasn't enough. "
                "Then the rally quattros made that sound famous."),
    ("future",  "Fifty years later, it's reportedly on its way out."),
    ("outro",   "Two and a half bangs per turn, in a lopsided order. That's the five cylinder."),
]
GAPS = {"what": 0.15, "crank": 0.2, "compare": 0.2, "rehook": 0.25, "key": 0.25, "overlap": 0.3,
        "history": 0.25, "future": 0.2, "outro": 0.3}
SAY = {}

META = {
    "title": "Why the Audi five cylinder sounds like that (1-2-4-5-3) #audi #5cylinder #cars",
    "description": (
        "A four-stroke cylinder fires once every two crank turns, so an inline five gets a bang every 144 degrees: "
        "two and a half per turn, between a four (two) and a six (three). Audi says the signature sound comes from "
        "the odd number of cylinders and the firing order 1-2-4-5-3, which alternates between neighbouring and more "
        "distant cylinders, with the exhaust manifold's shape adding to it.\n\n"
        "Each power stroke also overlaps the next by about 36 degrees, so a five runs smoother than a four. Audi "
        "launched its first five in the 1976 Audi 100 (a six didn't fit, a four wasn't enough), and the turbo "
        "quattro rally cars made it famous. The 2.5 TFSI in today's RS 3 makes 400 PS; the engine is reportedly "
        "leaving Audi's European line-up. Animation simplified and slowed; all engine sounds are synthesized.\n\n"
        "Which five-cylinder sounds best to you?"
    ),
    "tags": ["audi five cylinder", "5 cylinder sound", "why do 5 cylinders sound so good", "inline five",
             "firing order 12453", "audi rs3", "audi quattro", "five cylinder engine", "engine sound",
             "how engines work", "car facts"],
    "first_comment": "Next up: how Honda's F20C revved to nine thousand, how Bugatti's W16 works, or why the Mazda "
                     "787B four-rotor screamed? Vote below",
    "tiktok_caption": "Why the Audi five cylinder warbles: a bang every 144 degrees, firing order 1-2-4-5-3 "
                      "#audi #5cylinder #rs3 #cartok #howitworks",
    "sources": [
        "https://www.audi.com/en/media-releases/50-years-of-the-audi-five-cylinder-16921",
        "https://www.enginelabs.com/?p=287688",
        "https://jalopnik.com/2029238/5-cylinder-engines-pros-cons/",
        "https://carnoise.substack.com/p/an-ode-to-engine-orders",
        "https://www.carscoops.com/2026/03/audi-five-cylinder-discontinuation/",
    ],
}
