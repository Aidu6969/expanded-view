"""Episode: how Honda's F20C (S2000) revs to nine thousand. See research.md for every fact.
Open loop: "Everyone says the S2000 revs to nine thousand because of VTEC. But VTEC won't stop it blowing up. So what
does?" is paid off in the key beat (short stroke + light, forged parts + roller rockers), with Honda's own 2.2-litre
(longer stroke, lower redline) as the proof.
Different structure from the last five: a night mountain-pass hook with a roadster and a tach sweeping to 9,000, then a
big single-cylinder x-ray (slider-crank model) with stop/reverse markers at the dead centres, a force-vs-rpm parabola,
a cam / roller-rocker / valve / spring close-up where the valve floats off the closing flank toward the rising piston,
a broken-parts test-bench card, a bore-vs-stroke dimension beat with part chips, a piston-speed bar chart, and a
stroke-stretch (84 -> 90.7 mm) with the redline dropping."""
from ev.gfx import INK, RED

SLUG = "s2000-f20c"
TOPIC = "F20C"
SERIES = ("LEGENDARY ENGINES", 10)
SUBTITLE = ["Honda's 2.0 litre that", "revs to nine thousand"]
PUNCH = ("SHORT STROKE,", "LIGHT PARTS.")
HOOK_TITLE = [[("WHY THE ", INK), ("S2000", RED)], [("REVS TO 9,000", INK)]]
END_WORD = ("outro", "Short")
TOPIC_WORD = ("outro", "F20C.")

LINES = [
    ("hook",    "Everyone says the S2000 revs to nine thousand because of VTEC. But VTEC won't stop it blowing up. "
                "So what does?"),
    ("what",    "Here's what's really fighting it."),
    ("piston",  "Every piston stops dead and reverses twice a turn. At nine thousand, that's three hundred times a second."),
    ("square",  "And that force grows with the square of RPM. Seven to nine thousand? Two thirds more."),
    ("valve",   "Valves have it worse. A spring must snap each one shut. Too fast, and it floats off the cam."),
    ("rehook",  "Honda's test engines kept breaking pistons and valve gear. So how do you survive nine thousand?"),
    ("key",     "Make it short and light. The stroke is shorter than the bore, the pistons and rods are forged, "
                "and light rockers ride the cam on rollers."),
    ("result",  "Its pistons average twenty five meters a second. Honda says that was beyond the Formula One engines "
                "of the time."),
    ("proof",   "Proof? The later two point two got a longer stroke, and its redline fell to eight thousand."),
    ("outro",   "VTEC lets it breathe up there. Short stroke and light parts let it live there. That's the F20C."),
]
GAPS = {"what": 0.15, "piston": 0.2, "square": 0.2, "valve": 0.25, "rehook": 0.25, "key": 0.3, "result": 0.25,
        "proof": 0.25, "outro": 0.3}
SAY = {}
YT_DROP = ["square", "result"]   # 26th episode (even): YouTube gets the tighter cut

META = {
    "title": "How the S2000 revs to 9,000 (it's not just VTEC) #honda #s2000 #f20c",
    "description": (
        "Honda's F20C, the 2.0-litre four in the S2000, revs to 9,000 rpm. VTEC switches it to a high-lift cam so it "
        "can breathe up there, but surviving there is about the moving parts: every piston stops and reverses twice "
        "per crank turn, and the force to do it grows with the square of rpm. Valves have the same problem: above a "
        "certain speed the spring can't close them fast enough and they float off the cam.\n\n"
        "Honda's answer: a stroke (84 mm) shorter than the bore (87 mm), forged aluminium pistons, forged steel rods, "
        "light rocker arms on roller followers. Mean piston speed at 9,000 rpm is 25.2 m/s, which Honda says was "
        "beyond the F1 engines of the time. When the 2004 S2000 got a longer 90.7 mm stroke (2.2 litres), Honda "
        "lowered the rev limit to 8,000 rpm. Animation simplified and slowed; all sounds are synthesized.\n\n"
        "Which high-revving engine should we take apart next?"
    ),
    "tags": ["honda s2000", "f20c", "s2000 9000 rpm", "how does the s2000 rev so high", "f20c engine",
             "valve float", "piston speed", "honda vtec", "high revving engine", "how engines work", "jdm"],
    "first_comment": "Next up: Bugatti's W16 and its four turbos, the Mazda 787B four-rotor, or where the Hellcat "
                     "whine comes from? Vote below",
    "tiktok_caption": "How the Honda S2000 revs to 9,000 rpm, and why it's not just VTEC "
                      "#s2000 #f20c #honda #jdm #cartok",
    "sources": [
        "https://global.honda/en/about/history-digest/75years-history/chapter3/section2_8/page2.html",
        "https://hondanews.com/en-US/releases/release-5cf69ff7f30a01d81cc648004c34c870-honda-s2000-powertrain",
        "https://hondanews.com/releases/2004-honda-s2000-powertrain",
        "https://en.wikipedia.org/wiki/Honda_F20C_engine",
        "https://en.wikipedia.org/wiki/Valve_float",
        "https://en.wikipedia.org/wiki/Mean_piston_speed",
        "https://www.miata.net/garage/KnowYourCar/S11_Piston.html",
    ],
}
