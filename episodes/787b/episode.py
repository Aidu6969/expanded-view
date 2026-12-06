"""Episode: why the Mazda 787B's four-rotor R26B sounds like that. See research.md for every fact.
Open loop: "Everyone says the 787B is the best sounding race car ever. So where does that scream come from?" is paid off
in the key beat (the exhaust has no valve: the rotor tip sweeps past a port in the housing wall and the chamber blasts
out all at once, a sharp spike) and the pitch beat (four spikes per shaft turn at around nine thousand rpm).
Different structure from the last five (W16 traffic-light launch + turbo dials, F20C rev limit, Audi five firing dial,
rotary 13B "where are the valves", LS swap): a night race-straight fly-by with a live oscilloscope trace of the
scream, a four-rotor stack in 3/4 view firing in turn with a 3:1 shaft/rotor counter, a shaft-turn dial vs a V8 dial,
a face-on rotor whose apex sweeps past a PERIPHERAL exhaust port (modelled: the port opens to whichever chamber is
over it) with an exhaust-pressure graph (sharp spike vs a valve's soft bump), a scrolling spike train with an rpm
gauge, sliding intake trumpets, and a result card."""
from ev.gfx import INK, RED

SLUG = "787b"
TOPIC = "FOUR ROTOR"
SERIES = ("LEGENDARY ENGINES", 12)
SUBTITLE = ["Four rotors, no valves, and an", "exhaust that opens all at once"]
PUNCH = ("EVERY BANG HITS", "AT FULL FORCE.")
HOOK_TITLE = [[("WHY THE ", INK), ("MAZDA 787B", RED)], [("SOUNDS LIKE THAT", INK)]]
END_WORD = ("outro", "Every")
TOPIC_WORD = ("outro", "rotor.")

LINES = [
    ("hook",   "Everyone says the Mazda 787B is the best sounding race car ever. So where does that scream "
               "actually come from?"),
    ("what",   "Here's what's really going on inside its four rotor engine."),
    ("rotors", "The R26B stacks four rotors on one shaft. Each rotor turns once for every three turns of the shaft, "
               "so it fires once on every shaft turn."),
    ("v8",     "Four rotors, four bangs per turn. The same as a V8."),
    ("rehook", "So why doesn't it sound anything like one?"),
    ("key",    "The exhaust has no valve. It's a port in the housing wall. When the rotor's tip sweeps past, "
               "the burning chamber blasts out all at once. A sharp spike, not a soft bump."),
    ("pitch",  "And at around nine thousand RPM, that's six hundred spikes every second. A shriek."),
    ("intake", "To breathe that fast, its intake trumpets slide. Long for torque, short for power."),
    ("result", "Around seven hundred horsepower. In 1991 it won Le Mans, the only rotary ever to do it."),
    ("outro",  "No valve to soften it, just a port the rotor rips open. Every bang hits at full force. "
               "That's the four rotor."),
]
GAPS = {"what": 0.15, "rotors": 0.2, "v8": 0.2, "rehook": 0.25, "key": 0.3, "pitch": 0.25, "intake": 0.25,
        "result": 0.25, "outro": 0.3}
# YouTube cut A/B (28th episode = even): drop the intro line, the intake trumpets and the result card
YT_DROP = ["what", "intake", "result"]
SAY = {"787B": "seven eighty seven B", "1991": "nineteen ninety one", "Le": "luh", "Mans,": "mahn,"}

META = {
    "title": "Why the Mazda 787B sounds like that (four rotor engine explained) #mazda #787b #rotary",
    "description": (
        "The Mazda 787B's R26B is a four-rotor Wankel: four 654 cc rotors (2.6 litres) on one eccentric shaft. "
        "Each rotor turns once for every three turns of the shaft and gives one power pulse per shaft turn, so four "
        "rotors give four pulses per turn, as many as a V8.\n\n"
        "The difference is how the exhaust gets out. There is no poppet valve: the exhaust is a port cut into the "
        "rotor housing's wall, and the rotor's tip uncovers it in a sudden sweep, so each pulse is sharp and rich in "
        "high harmonics. At around 9,000 rpm that is about 600 pulses a second. The 1991 car made around 700 PS, "
        "used continuously variable telescopic intake trumpets and three spark plugs per rotor, and won the 1991 "
        "24 Hours of Le Mans, the only win by a rotary-engined car. Animation simplified and slowed; the car shown "
        "is a generic illustration; sounds synthesized.\n\n"
        "What's the best sounding race car ever, if not this one?"
    ),
    "tags": ["mazda 787b", "787b", "four rotor engine", "r26b", "rotary engine sound", "why rotary engines sound "
             "like that", "le mans 1991", "wankel engine", "4 rotor", "rotary engine explained", "jdm", "how it works"],
    "first_comment": "Next: where the Hellcat supercharger whine comes from, how your clutch really works, or what a "
                     "differential does in every corner? Vote below",
    "tiktok_caption": "Why the Mazda 787B four rotor sounds like that: no exhaust valve, 600 sharp pulses a second "
                      "#mazda #787b #rotary #lemans #carsoftiktok",
    "sources": [
        "https://www.mazda.com/en/experience/mspr/motorsports/lemans/r26b/",
        "https://en.wikipedia.org/wiki/Mazda_787B",
        "https://en.wikipedia.org/wiki/Wankel_engine",
        "https://www.mulsannescorner.com/mazdar26b.html",
        "https://www.evo.co.uk/mazda/206847/mazda-787b-the-anatomy-of-a-rotary-le-mans-icon",
        "https://getcarsounds.com/engines/rotary/",
    ],
}
