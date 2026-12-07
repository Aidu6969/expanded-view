"""Episode: where the Hellcat supercharger whine comes from. See research.md for every fact.
Open loop: "Everyone knows the Hellcat's supercharger whine. But nothing in there is a whistle. So what's actually
singing?" is paid off in the key beat (air leaves in bursts: each trapped pocket pops open at the outlet) and the
pitch beat (three puffs per turn of the fast screw, around twelve hundred a second = one note).
Different structure from the last five (787B night straight + oscilloscope, W16 launch + turbo dials, F20C rev limit,
Audi five firing dial, rotary 13B): a muscle coupe pulling away on a city street with a live SPECTRUM analyser (one
bar = the whine, sliding up with revs), a face-on belt drive with a 2.36:1 turn counter, a 3/4 slice-stack of the
3-lobe / 5-lobe helical screws (female profile generated as the conjugate of the male, so they never touch), a
top-view pocket that slides and shrinks toward the outlet, puffs counted one by one into a pressure trace, a blower
tach to 24,000 rpm with 3 x 400 = 1,200 per second, and a result card."""
from ev.gfx import INK, RED

SLUG = "hellcat-whine"
TOPIC = "BLOWER WHINE"
SERIES = ("LEGENDARY ENGINES", 13)
SUBTITLE = ["Supercharger whine: squeezed air", "leaving in rapid-fire bursts"]
PUNCH = ("FASTER BURSTS,", "HIGHER PITCH.")
HOOK_TITLE = [[("WHAT MAKES THE ", INK)], [("SUPERCHARGER WHINE", RED)]]
END_WORD = ("outro", "Faster")
TOPIC_WORD = ("outro", "whine.")

LINES = [
    ("hook",   "Everyone knows the Hellcat's supercharger whine. But nothing in there is a whistle. "
               "So what's actually singing?"),
    ("what",   "Here's what's really going on under that hood."),
    ("belt",   "A belt from the crankshaft spins the supercharger, about two and a third times faster than the "
               "engine."),
    ("rotors", "Inside, two twisted screws turn without touching. One has three lobes, the other has five."),
    ("trap",   "Air gets trapped between them, and the pocket shrinks as it slides toward the engine."),
    ("rehook", "So why would squeezing air whine?"),
    ("key",    "Because it leaves in bursts. Each time a pocket reaches the outlet, it pops open. "
               "One puff, then the next, then the next."),
    ("pitch",  "The fast screw hits twenty four thousand RPM. Three puffs a turn, around twelve hundred a second. "
               "Your ear can't separate them, so it hears one note."),
    ("result", "In the first Hellcat, that meant up to eleven point six psi of boost and seven hundred and seven horsepower."),
    ("outro",  "No whistle, no fan, just air escaping in tiny bursts. Faster bursts, higher pitch. "
               "That's blower whine."),
]
GAPS = {"what": 0.15, "belt": 0.2, "rotors": 0.2, "trap": 0.2, "rehook": 0.25, "key": 0.3, "pitch": 0.25,
        "result": 0.25, "outro": 0.3}
SAY = {"psi": "P S I"}

META = {
    "title": "Where the Hellcat supercharger whine comes from #hellcat #supercharger #dodge",
    "description": (
        "The Hellcat's 6.2 litre HEMI wears a 2.4 litre IHI twin-screw supercharger, belt driven at 2.36 times "
        "crankshaft speed. Inside, a three-lobe and a five-lobe helical rotor turn in opposite directions without "
        "touching. Air is trapped between them, and the pocket shrinks as it moves toward the outlet, so the air is "
        "compressed inside the case (a Roots blower only moves air).\n\n"
        "The whine is not a whistle. Each pocket opens to the outlet in a burst, and the bursts come so fast you hear "
        "one note. The fast rotor turns at up to 24,000 rpm, three pockets per turn: around 1,200 pulses a second. "
        "Rev higher, the bursts come faster, the pitch climbs. The 2015 Hellcat made up to 11.6 psi and 707 hp. "
        "Animation simplified and slowed; the car shown is a generic illustration; sounds synthesized.\n\n"
        "Which supercharger sounds best to you: twin-screw, Roots or centrifugal?"
    ),
    "tags": ["hellcat whine", "supercharger whine", "hellcat supercharger", "twin screw supercharger",
             "how a supercharger works", "dodge hellcat", "supercharger sound", "6.2 hemi", "srt hellcat",
             "supercharger explained", "how it works", "engineering"],
    "first_comment": "Next: how your clutch really works, what a differential does in every corner, or how oil "
                     "reaches every part of your engine? Vote below",
    "tiktok_caption": "Where the Hellcat supercharger whine comes from: twin screws, ~1,200 air bursts a second "
                      "#hellcat #supercharger #dodge #carsoftiktok #howitworks",
    "sources": [
        "https://www.enginelabs.com/?p=97954",
        "https://www.enginelabs.com/?p=8185",
        "https://www.slashgear.com/1645827/hellcat-supercharger-type-fit-5-7-hemi",
        "https://www.slashgear.com/1575028/twin-screw-supercharger-explained/",
        "https://jalopnik.com/1933856/roots-supercharger-pros-cons/",
        "https://low-offset.com/workshop/supercharger-whine",
        "https://patents.google.com/patent/US4564345",
        "https://www.hagerty.com/media/?p=298993",
    ],
}
