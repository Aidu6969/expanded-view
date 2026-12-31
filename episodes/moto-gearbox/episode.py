"""Episode: how a motorcycle (sequential) gearbox actually works. See research.md for every fact.
Open loop: "neutral isn't at the bottom, it's hiding between first and second. Why would anyone build it that way?"
is paid off in the key beat (neutral isn't a gear: it's a half-step stop on the shift drum) and the "why" beat
(a panic stomp always finds first, never neutral). Re-hook: "So where does neutral fit?".
Different structure from the last five (dual clutch night race-track side-on + 3/4 gear train, wastegate daytime
driver's-eye on-ramp, derailleur sunrise hill side profile, planetary dusk driveway, limited slip snowy rear view):
a RIDER'S-EYE view down at a dash + foot at a red light (indicator 1 -> N -> 2 with the boot on the lever), an x-ray
dive into the crankcase, then a FLAT FRONT SECTION of a shift drum seen side-on with its grooves UNROLLED into a
map (fork pins riding the tracks), three forks sliding dog rings on a constant-mesh gear row, a ratchet pawl that
indexes the drum one step per click, a detent star with the half-step neutral notch, and a top-down panic-stop
lane where the stomp count is tallied against two layouts.
"""
from ev.gfx import INK, RED

SLUG = "moto-gearbox"
TOPIC = "SEQUENTIAL"
SERIES = ("HOW IT WORKS", 26)
SUBTITLE = ["One click, one gear, no skipping:", "neutral is a half step"]
PUNCH = ("NEUTRAL WAS", "NEVER A GEAR.")
HOOK_TITLE = [[("HOW A ", INK), ("MOTORCYCLE", RED)], [("GEARBOX ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "neutral", 1)      # "Neutral was never a gear."
TOPIC_WORD = ("outro", "sequential")

LINES = [
    ("hook",    "On almost every motorcycle, neutral isn't at the bottom. It's hiding between first and second. "
                "Why would anyone build it that way?"),
    ("what",    "Here's how a motorcycle gearbox really works."),
    ("parts",   "Every gear pair is always in mesh, spinning freely. A gear only drives when a sliding ring of dogs "
                "locks it to its shaft."),
    ("drum",    "Your foot never touches those gears. The lever clicks a ratchet that turns a drum. Grooves cut in "
                "the drum steer the forks that slide the dogs."),
    ("how",     "One click turns the drum one step, so you can't skip a gear. Up for higher, down for lower."),
    ("rehook",  "So where does neutral fit?"),
    ("key",     "It isn't a gear at all. It's a stop halfway between first and second, where every dog is free. "
                "Lift the lever half a click, and you land there."),
    ("why",     "Now picture a panic stop. You stomp down again and again. If neutral were at the bottom, you'd "
                "coast with no engine braking. This way, stomping always finds first."),
    ("outro",   "Stomp for first, half a click for neutral. Neutral was never a gear. That's a sequential gearbox."),
]
GAPS = {"what": 0.15, "parts": 0.2, "drum": 0.2, "how": 0.2, "rehook": 0.25, "key": 0.25, "why": 0.25,
        "outro": 0.3}
SAY = {}

META = {
    "title": "How a motorcycle gearbox works (why neutral is between 1st and 2nd) #motorcycle #bikes #howitworks",
    "description": (
        "Almost every motorcycle shifts 1-N-2-3-4-5-6. The gears inside are always in mesh and spin freely on their "
        "shafts; a gear only drives when a sliding ring of dogs locks it to its shaft. Your foot never touches them: "
        "the shift lever works a ratchet that turns a shift drum, and grooves cut in the drum steer the forks that "
        "slide the dogs. One click, one step, so you can't skip a gear.\n\n"
        "Neutral isn't a gear. It's a stop on the drum halfway between first and second where no dogs are engaged, "
        "reached with a half click. The usual reason it sits there: in a panic stop riders stomp the lever down "
        "repeatedly, and with this layout they always end up in first, with engine braking, instead of coasting in "
        "neutral. Simplified illustration, animation slowed, sounds synthesized.\n\n"
        "Have you ever hit a false neutral between gears?"
    ),
    "tags": ["how a motorcycle gearbox works", "motorcycle transmission", "why is neutral between first and second",
             "sequential gearbox", "motorcycle neutral", "shift drum", "motorcycle shifting", "1 down 5 up",
             "how motorcycles work", "motorcycle gears explained", "engineering explained"],
    "first_comment": "Next: how an intercooler cools boost, how a motorcycle quickshifter shifts without the clutch, "
                     "or how a carburetor meters fuel? Vote below",
    "tiktok_caption": "How a motorcycle gearbox works, and why neutral hides between first and second #motorcycle "
                      "#bikes #biketok #howitworks #motorcyclesoftiktok",
    "sources": [
        "https://en.wikipedia.org/wiki/Sequential_manual_transmission",
        "https://www.cycleworld.com/how-motorcycles-w%c2%b7o%c2%b7r%c2%b7k-4/",
        "https://engineerfix.com/why-is-first-gear-down-on-a-motorcycle/",
        "https://www.slashgear.com/2176222/what-does-n-mean-motorcycle-gear-shift-indicator-why-come-after-1/",
        "https://www.motorcyclistonline.com/motorcycle-transmissions-and-false-neutrals-mc-garage-videos",
    ],
}
