"""Episode: how a carburetor actually works. See research.md for every fact.
Open loop: "Everyone says the engine sucks fuel out of a carburetor. But nothing really sucks. So what's pushing it?"
is paid off only in the key beat (the atmosphere, through the bowl vent, presses fuel into the low-pressure venturi).
Re-hook: "So what shoves the fuel up that tube?".
Different structure from the last five (moto gearbox rider's-eye at a red light, dual clutch night race track,
wastegate driver's-eye on-ramp, derailleur sunrise hill, planetary dusk driveway): a FROSTY-MORNING look DOWN into a
classic pickup's open engine bay (round air cleaner on a V8), the lid lifts off and the view drops down the throat
into a FLAT VERTICAL SECTION of a single-barrel downdraft carburetor: air horn + choke plate, venturi waist, main
nozzle, throttle plate, float bowl with float + needle valve, vent tube and main jet. Air is drawn as particles
whose speed comes from continuity (v = Q / width), the pressure at the waist from Bernoulli, and the fuel flow from
the pressure difference, so the metering shown is the real proportional law.
"""
from ev.gfx import INK, RED

SLUG = "carburetor"
TOPIC = "CARBURETOR"
SERIES = ("HOW IT WORKS", 27)
SUBTITLE = ["Fast air, low pressure:", "the atmosphere meters the fuel"]
PUNCH = ("THE AIR DOES", "THE PUSHING.")
HOOK_TITLE = [[("HOW A ", INK), ("CARBURETOR", RED)], [("ACTUALLY WORKS", INK)]]
END_WORD = ("outro", "the", 0)         # "The air does the pushing."
TOPIC_WORD = ("outro", "carburetor.")

LINES = [
    ("hook",    "Everyone says the engine sucks fuel out of a carburetor. But nothing really sucks. "
                "So what's pushing it?"),
    ("what",    "Here's how a carburetor actually works, with no computer at all."),
    ("problem", "Gasoline needs almost fifteen times its weight in air to burn completely, and that mix has to hold "
                "from idle to flat out."),
    ("parts",   "Fuel waits in a float bowl. A float shuts a needle valve, so the level stays put. A thin tube runs "
                "from the bowl into a narrow waist, the venturi."),
    ("how",     "Open the throttle and air rushes in. In the waist it speeds up, and its pressure drops."),
    ("rehook",  "So what shoves the fuel up that tube?"),
    ("key",     "The air sitting on the bowl. It's vented, so ordinary air pressure presses on the fuel and forces it "
                "into the low pressure stream, as a mist."),
    ("result",  "More air, lower pressure, more fuel. The airflow meters its own fuel, and a tiny brass jet sets the "
                "ratio."),
    ("choke",   "On a cold start, a choke plate closes up top. Pressure falls further, and the mix runs richer."),
    ("outro",   "No sensors and no computer, just pressure. The air does the pushing. That's a carburetor."),
]
GAPS = {"what": 0.15, "problem": 0.2, "parts": 0.2, "how": 0.2, "rehook": 0.25, "key": 0.25, "result": 0.25,
        "choke": 0.25, "outro": 0.3}
SAY = {}
YT_DROP = ["what", "problem"]   # 46th episode (even): YouTube gets the tighter cut

META = {
    "title": "How a carburetor works (the engine doesn't suck the fuel in) #cars #carburetor #howitworks",
    "description": (
        "A carburetor mixes fuel into the air going into the engine with no electronics. Fuel sits in a float bowl "
        "whose float closes a needle valve to hold the level steady. A small nozzle runs from the bowl into the "
        "venturi, a narrow waist in the air passage. When the throttle opens, air speeds up through the waist and "
        "its pressure drops.\n\n"
        "The bowl is vented, so ordinary atmospheric pressure on the fuel pushes it through the main jet and out of "
        "the nozzle into the low-pressure stream, where it breaks up into a mist. More airflow means lower pressure "
        "and more fuel, so the air meters its own fuel; the jet's drilled hole sets the ratio. For a cold start the "
        "choke plate restricts the inlet, lowering the pressure further and richening the mix. Simplified "
        "single-barrel illustration, animation slowed, sounds synthesized.\n\n"
        "Have you ever had to rebuild or tune a carburetor?"
    ),
    "tags": ["how a carburetor works", "carburetor explained", "carburetor", "venturi effect", "how carbs work",
             "float bowl", "choke", "carburetor vs fuel injection", "bernoulli principle", "classic cars",
             "engineering explained"],
    "first_comment": "Next: how an intercooler cools boost, how a motorcycle quickshifter shifts without the clutch, "
                     "or how an engine's throttle body works? Vote below",
    "tiktok_caption": "How a carburetor works: the engine doesn't actually suck the fuel in. So what pushes it? "
                      "#carburetor #cars #carsoftiktok #howitworks #classiccars",
    "sources": [
        "https://en.wikipedia.org/wiki/Carburetor",
        "https://www.holley.com/blog/post/carb_class_basic_principals_of_carburetor_operation/",
        "https://explainthatstuff.com/how-carburetors-work.html",
        "https://www.revzilla.com/common-tread/how-does-a-carburetor-work",
        "https://www.aopa.org/news-and-media/all-news/2012/april/flight-training-magazine/how-it-works",
    ],
}
