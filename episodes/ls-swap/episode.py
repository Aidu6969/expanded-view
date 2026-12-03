"""Episode: Why everyone LS swaps everything. See research.md for every fact.
Open loop: "Everyone says just LS swap it ... So why does one engine fit in everything?" is paid off in the key beat
(the heads carry no cams, so a bigger engine is about six inches narrower than a four-cam 5.0).
Different structure from the last five: a garage hook where one V8 drops off an engine crane into three different
car silhouettes, then a 3/4 front cross-section of a V8 that MORPHS from a four-cam head layout into the LS pushrod
layout, a zoomed cam -> lifter -> pushrod -> rocker -> valve train driven by one cam model, a ghost-overlay width
comparison with dimension bars, and a junkyard price tag + rev-limit catch."""
from ev.gfx import INK, RED

SLUG = "ls-swap"
TOPIC = "LS SWAP"
SERIES = ("LEGENDARY ENGINES", 8)
SUBTITLE = ["One cam in the block,", "small heads, fits anywhere"]
PUNCH = ("ONE CAM. SMALL HEADS.", "CHEAP POWER.")
HOOK_TITLE = [[("WHY EVERYONE ", INK), ("LS SWAPS", RED)], [("EVERYTHING", INK)]]
END_WORD = ("outro", "One")
TOPIC_WORD = ("outro", "LS")

LINES = [
    ("hook",    "Everyone says just LS swap it. Miatas, Land Rovers, even Lexus sedans. "
                "So why does one engine fit in everything?"),
    ("what",    "Here's what's really going on."),
    ("problem", "A V8 is two rows of cylinders in a V, so it's wide. And many modern V8s add two camshafts "
                "on top of each head. Four cams, out wide."),
    ("parts",   "GM's LS, from nineteen ninety-seven, does it the old way. One camshaft, buried in the block, "
                "right in the middle."),
    ("how",     "Each lobe lifts a lifter. The lifter shoves a long pushrod up to a rocker arm, "
                "which tips and pushes the valve open."),
    ("rehook",  "So how does a bigger engine end up smaller?"),
    ("key",     "The heads carry no cams, so they stay small. Next to a four cam five litre V8, "
                "a stock LS is about six inches narrower."),
    ("result",  "And junkyard five point threes are everywhere, often under a thousand dollars. "
                "The catch? All that pushrod hardware limits how high it can rev."),
    ("outro",   "One cam, small heads, cheap power. That's the LS swap."),
]
GAPS = {"what": 0.15, "problem": 0.2, "parts": 0.2, "how": 0.2, "rehook": 0.25, "key": 0.25,
        "result": 0.2, "outro": 0.25}
SAY = {"gm's": "G M's"}
YT_DROP = ["what", "how"]   # 24th episode (even): YouTube gets the tighter cut

META = {
    "title": "Why everyone LS swaps everything (how an LS V8 works) #lsswap #v8 #cars",
    "description": (
        "GM's LS V8 (first the LS1 in the 1997 Corvette) uses one camshaft in the block, between the cylinder banks. "
        "Each cam lobe lifts a lifter, which pushes a pushrod up to a rocker arm that opens the valve: two valves per "
        "cylinder. Many modern V8s instead put two camshafts on each cylinder head, four in total, which makes the "
        "heads bigger and the engine wider.\n\n"
        "Because the LS heads carry no cams, a stock LS is roughly six inches narrower than a four-cam 5.0 V8 "
        "(about 24 vs 30 inches, approximate), so it fits in small engine bays. Junkyard 4.8 and 5.3 versions are "
        "common and often under $1,000. The trade-off: pushrod valvetrain mass limits how high it can rev. "
        "Animation simplified and slowed, not to scale.\n\n"
        "What's the weirdest car you've seen with an LS in it?"
    ),
    "tags": ["ls swap", "ls engine", "how an ls works", "pushrod engine", "pushrod vs overhead cam", "ls1",
             "5.3 ls swap", "v8 engine", "chevy ls", "engine swap", "how engines work", "car facts"],
    "first_comment": "Next up: why Audi's five-cylinder warbles, how a 2-litre Honda revved to nine thousand, or how "
                     "Bugatti's W16 works? Vote below",
    "tiktok_caption": "Why everyone LS swaps everything: one cam in the block, small heads, about 6 inches narrower "
                      "#lsswap #v8 #cartok #engine #howitworks",
    "sources": [
        "https://www.slashgear.com/1557694/why-ford-coyote-engine-bigger-than-general-motors-ls/",
        "https://www.slashgear.com/1530921/ls-engine-swaps-explained/",
        "https://jalopnik.com/2179425/why-gm-chevrolet-ls-series-v8-is-popular-engine-swap/",
        "https://www.corvetteactioncenter.com/tech/knowledgebase/print-386.html",
        "https://www.designnews.com/automotive-engineering/tech-tidbit-why-%E2%80%9Cobsolete%E2%80%9D-pushrod-engine-design-better-modern-overhead-cams",
        "https://www.speedwaymotors.com/the-toolbox/engines-that-fit-my-car-dimensions-for-common-engine-swaps/130014",
    ],
}
