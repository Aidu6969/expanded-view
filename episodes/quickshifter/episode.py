"""Episode: how a motorcycle quickshifter actually works. See research.md for every fact.
Open loop: "Everyone says a quickshifter changes gear for you. It never touches a gear. So how does this bike shift
flat out, with no clutch?" is paid off only in the key beat (it cuts the spark or fuel for ~50 ms, the loaded dogs go
slack and the rider's own foot pressure slides them across). Re-hook: "So what does it do with that?".
Different structure from the last five (intercooler head-on hatchback on a hot highway, carburetor looking down into an
engine bay, moto gearbox rider's-eye at a red light, dual clutch night race track, wastegate driver's-eye on-ramp):
a SIDE-ON chase shot of a generic sport bike flat out on a sunny coastal straight (tach sweeping to the shift light,
THROTTLE 100 % / CLUTCH UNTOUCHED chips, the boot flicks the lever, 3 -> 4), x-ray dive into the crankcase, a 3/4 view
of a dog ring between two gears with a magnifier into an UNROLLED DOG MAP (dogs as blocks around the circumference,
torque pressing the flanks, friction vs fork push), a live ENGINE TORQUE vs MILLISECONDS trace (600 ms manual shift vs
a 50 ms cut notch), a shift-linkage diagram with a strain-gauge sensor and a force meter crossing its threshold, and a
comparison of shift times.
"""
from ev.gfx import INK, RED

SLUG = "quickshifter"
TOPIC = "QUICKSHIFTER"
SERIES = ("HOW IT WORKS", 29)
SUBTITLE = ["It never moves a gear:", "it cuts power for a blink"]
PUNCH = ("THE ENGINE", "JUST LETS GO.")
HOOK_TITLE = [[("HOW A ", INK), ("QUICKSHIFTER", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "the", 1)         # "The engine just lets go."
TOPIC_WORD = ("outro", "quickshifter.")

LINES = [
    ("hook",    "Everyone says a quickshifter changes gear for you. It never touches a gear. "
                "So how does this bike shift flat out, with no clutch?"),
    ("what",    "Here's how a quickshifter really works."),
    ("problem", "Under power, the engine shoves the dogs of your gear hard together. Loaded like that, the fork "
                "can't slide them apart."),
    ("normal",  "Normally you'd unload them yourself. Roll off, pull the clutch, shift. That takes a typical rider "
                "about six hundred milliseconds."),
    ("sensor",  "A quickshifter adds one sensor to the shift rod, a spring switch or a strain gauge. Press up on the lever, "
                "and it feels the force."),
    ("rehook",  "So what does it do with that?"),
    ("key",     "It tells the computer to cut the power, killing the spark or the fuel for about fifty milliseconds. "
                "The dogs go slack, your foot slides them out, and the next gear's dogs drop in. Then the power's "
                "back."),
    ("result",  "You never lift the throttle, and drive is back in a fraction of the time. Going down, an auto blipper does the opposite, and blips the throttle "
                "to match the revs."),
    ("outro",   "Your foot still moves the gears. The engine just lets go. That's a quickshifter."),
]
GAPS = {"what": 0.15, "problem": 0.2, "normal": 0.2, "sensor": 0.2, "rehook": 0.25, "key": 0.25, "result": 0.25,
        "outro": 0.3}
SAY = {"quickshifter": "quick shifter", "quickshifter.": "quick shifter"}
YT_DROP = ["normal", "result"]   # 48th episode (even): YouTube gets the tighter cut

META = {
    "title": "How a quickshifter works (it never touches a gear) #motorcycle #bikes #howitworks",
    "description": (
        "Under power, the engine presses the dogs of the engaged gear hard against each other, so the shift fork "
        "can't slide them apart. On a normal shift you unload them yourself: roll off the throttle, pull the clutch, "
        "shift, which takes a typical rider around 600 milliseconds.\n\n"
        "A quickshifter adds a sensor to the shift rod (a spring-loaded switch or a strain gauge). When your foot "
        "presses on the lever, it signals the engine computer to cut the ignition or the fuel for a few tens of "
        "milliseconds. The dogs go slack, your foot's pressure slides them across, the next gear engages and power "
        "returns, with the throttle still open. On the way down, an auto blipper opens the throttle for a moment to "
        "match the revs. Simplified illustration, example numbers, animation slowed, sounds synthesized.\n\n"
        "Would you pay extra for a quickshifter on your next bike?"
    ),
    "tags": ["how a quickshifter works", "quickshifter", "quickshifter explained", "motorcycle quickshifter",
             "clutchless shifting", "auto blipper", "shift without clutch", "motorcycle gearbox",
             "how motorcycles work", "sportbike", "engineering explained"],
    "first_comment": "Next: how a blow-off valve works, how a throttle body works, or how a motorcycle slipper "
                     "clutch works? Vote below",
    "tiktok_caption": "How a quickshifter works: it never touches a gear. So how does it shift with no clutch? "
                      "#quickshifter #motorcycle #biketok #howitworks #motorcyclesoftiktok",
    "sources": [
        "https://en.wikipedia.org/wiki/Quickshifter",
        "https://www.revzilla.com/common-tread/how-does-a-quickshifter-work",
        "https://www.rideapart.com/news/253952/ask-rideapart-how-do-motorcycle-quick-shifters-work/",
        "https://bennetts.co.uk/bikesocial/reviews/products/motorcycle-technology/motorcycle-quickshifters-are-they-safe-how-work",
        "https://www.ktm.com/en-be/tech-guide/quickshifter.html",
        "https://motorcyclistonline.com/how-quickshifters-work-and-why-theyre-awesome",
    ],
}
