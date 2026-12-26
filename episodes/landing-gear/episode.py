"""Episode: how landing gear works (retraction, uplock, over-centre side brace, gravity free-fall). See research.md.
Open loop: "If a jet loses all its hydraulic power, its landing gear still comes down and locks. With what?" is paid
off in the key beat (a handle releases the uplocks, the gear falls on its own weight, springs lock the braces past
centre). Re-hook: "So what stops it folding back up under the weight of the whole plane?" -> over-centre brace.
Different structure from the last five (timing belt motorway x-ray + front schematic, torque converter driver's-seat
POV + half-section, disc brakes night stop + force ledger, differential top-down corner, engine oil dusk highway +
bearing magnifier): a DUSK FINAL-APPROACH airliner seen from below and behind with a hydraulic gauge falling to zero,
then ONE FRONT VIEW of a side-retracting main gear (leg on a trunnion, hydraulic actuator, two-link side brace with a
lock link, uplock hook in the wheel well) driven by real linkage kinematics (circle-intersection knee), a knee-angle
dial that crosses the straight line, a load-arrow test on both sides of centre, and a cockpit gear panel with three
green lights."""
from ev.gfx import INK, RED

SLUG = "landing-gear"
TOPIC = "LANDING GEAR"
SERIES = ("HOW IT WORKS", 18)
SUBTITLE = ["Lifted by hydraulics, held up by a hook,", "locked down by a brace past straight."]
PUNCH = ("FLUID LIFTS IT.", "GEOMETRY HOLDS IT.")
HOOK_TITLE = [[("HOW ", INK), ("LANDING GEAR", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "Fluid")
TOPIC_WORD = ("outro", "landing")

LINES = [
    ("hook",   "If a jet loses all its hydraulic power, its landing gear still comes down and locks. With what?"),
    ("what",   "Here's how landing gear really works."),
    ("up",     "After takeoff, a hydraulic actuator swings each leg up into the wheel well, out of the wind, to cut "
               "drag."),
    ("uplock", "At the top, a spring loaded hook called the uplock grabs a pin on the leg, so it stays up even if "
               "the pressure fades."),
    ("down",   "For landing, the uplock lets go, and the actuator pushes the leg back down."),
    ("rehook", "So what stops it folding back up under the weight of the whole plane?"),
    ("brace",  "A folding side brace. Its two halves straighten, then go a few degrees past straight, against a "
               "stop."),
    ("lock",   "Now the landing load pushes it harder into the stop, not out of it. A spring holds it there, and "
               "a light turns green."),
    ("key",    "And with no hydraulics? Pilots pull a handle that releases the uplocks. The gear falls under its "
               "own weight, and springs lock the braces past center."),
    ("outro",  "Three greens. Down and locked. Fluid lifts it. Geometry holds it. That's landing gear."),
]
GAPS = {"what": 0.15, "up": 0.2, "uplock": 0.2, "down": 0.2, "rehook": 0.3, "brace": 0.25, "lock": 0.2,
        "key": 0.35, "outro": 0.3}
SAY = {}
YT_DROP = ["what"]

META = {
    "title": "How landing gear works: why it comes down with no hydraulics #aviation #planes #howitworks",
    "description": (
        "After takeoff a hydraulic actuator swings each main gear leg up into the wheel well to cut drag. A "
        "spring-loaded uplock hook catches a pin on the leg, so the gear stays up even if hydraulic pressure fades. "
        "For landing the uplock releases and the actuator lowers the leg.\n\n"
        "What keeps it from folding under the plane's weight is a two-piece side brace that goes a few degrees past "
        "straight against a stop (over-centre), so landing loads push it further into the stop. A spring holds it "
        "there and the cockpit shows three green lights. If the hydraulics fail, crews pull a handle that releases "
        "the uplocks and the gear free-falls into place (on the Boeing 737 the handles sit under a floor panel). "
        "Simplified schematic, not to scale, one leg shown, sounds synthesized.\n\n"
        "Would you trust gravity to put your wheels down?"
    ),
    "tags": ["how landing gear works", "landing gear", "airplane landing gear", "landing gear retraction",
             "gear free fall", "over center lock", "uplock", "aviation", "how planes work", "pilot",
             "engineering", "boeing 737"],
    "first_comment": "Next: how a jet engine makes most of its thrust without fire, why old planes had star-shaped "
                     "radial engines, or what happens to your trash inside a garbage truck? Vote below",
    "tiktok_caption": "How landing gear works: why a jet's wheels still come down and lock with no hydraulics "
                      "#aviation #planes #pilot #avgeek #howitworks",
    "sources": [
        "https://www.aircraftsystemstech.com/p/landing-gear-emergency-extension-systems.html",
        "https://open-exam-prep.com/study-guides/faa-amt-airframe/aircraft-landing-gear-systems/retraction-mechanisms-alignment",
        "https://www.aopa.org/news-and-media/all-news/2018/june/flight-training-magazine/how-it-works-gear-extension",
        "https://aopa.org/news-and-media/all-news/2020/august/flight-training-magazine/how-it-works-retractable-landing-gear",
        "https://www.law.cornell.edu/cfr/text/14/25.729",
        "https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/amt_airframe_hb_vol_2.pdf",
    ],
}
