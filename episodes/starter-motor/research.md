# Starter motor: research

Sources read 2026-12-02. Every claim the narration makes is below.

## Facts stated in the video
1. **A small gear (the pinion) moves out, meshes with the engine and turns it; it engages only while starting.**
   "The teeth of the ring gear are driven by the smaller gear (known as the pinion) of the starter motor." "The pinion
   engages the starter ring only during starting and once the engine is running the pinion withdraws."
   https://en.wikipedia.org/wiki/Starter_ring_gear . The solenoid "pushes a pinion gear (connected to the motor) to
   automatically engage with the flywheel" via a rod and fork. https://us.haynes.com/blogs/tips-tutorials/beginner-s-guide-what-starter-motor-and-what-does-it-do
2. **The engine can't start itself; something has to turn it first.** "Internal combustion engines are feedback
   systems"; "the first two strokes must be powered in some other way than from the engine itself."
   https://en.wikipedia.org/wiki/Starter_(engine) . "An internal combustion engine needs to turn over and allow airflow
   inside to combust the fuel." https://carfromjapan.com/article/how-a-car-starter-works
3. **The starter motor is an electric motor mounted on the engine with the pinion on its drive end; the ring gear is
   on the flywheel.** Starter "fitted to the outer diameter of the flywheel" (ring gear, Wikipedia above); starter
   motor has the solenoid "mounted on it" (Starter (engine), above); flywheel "has a number of teeth around its
   perimeter", pinion "very small in relation to the flywheel". https://theengineeringmindset.com/starter-motor-explained/
4. **Turning the key sends a small current to the solenoid, an electromagnet.** "When the ignition switch is turned
   on, a small electric current is sent through the starter solenoid." https://en.wikipedia.org/wiki/Starter_solenoid .
   "The solenoid plunger is essentially an electromagnet." (carfromjapan, above)
5. **Two jobs, in this order: push the pinion into the ring gear, then close heavy contacts for the motor current.**
   Solenoid "operates a plunger or lever which forces the pinion into mesh with the ring gear" and "close[s] a pair of
   heavy contacts, thus relaying a large electric current through the starter motor" (Starter solenoid, above).
   Order: the plunger moves the pinion into engagement, and "as the plunger reaches the end of its travel, it also
   closes a set of electrical contacts" that power the motor. MAHLE, Starters & Alternators design & function
   brochure: https://www.mahle-aftermarket.com/media/local-media-north-america/pdfs-&-thumbnails/rotating-electric/starters_alternators-design-&-function-brochure-re-1-326.pdf
6. **Hundreds of amps.** MAHLE (above): starter current consumption "approx. 200–2,500 A" (cars at the low end, big
   diesels at the high end). Narration says "hundreds of amps", which holds for cars.
7. **Motor spins thousands of RPM; the engine turns only around a hundred; small gear on a big ring trades speed for
   torque.** MAHLE (above): speed needed "to reach the point of self-sustained operation approx. 70–120 rpm", starter
   armature at that point "approx. 3,000–6,000 rpm". Pinion small vs flywheel, so it "must rotate at a fairly high
   speed" (Engineering Mindset). Torque multiplication = ring-gear teeth / pinion teeth
   https://www.enginelabs.com/?p=38348 . Narration: "thousands of RPM", "only around a hundred".
8. **Once the engine fires it races up to idle and would drive the starter.** MAHLE: engine speed rises quickly to
   idle while the pinion may still be engaged; the freewheel prevents the starter motor being driven too fast.
9. **The pinion sits on a one-way (overrunning) clutch: it can drive the engine, the engine can't drive it back.**
   The pinion connects through an overrunning clutch "which permits the pinion to transmit drive in only one direction.
   This prevents the engine driving the starter." (Starter (engine), above). "The overrunning clutch protects the
   electrical motor." (Engineering Mindset).
10. **Like a bicycle wheel freewheeling when you stop pedalling.** A bicycle freewheel is the same kind of one-way
    (overrunning) clutch: https://en.wikipedia.org/wiki/Freewheel . Used as an analogy only.
11. **Let go of the key, a spring pulls the pinion back out.** "a spring in the solenoid assembly pulls the pinion gear
    away from the ring gear" (Starter (engine)); "The spring pushes the lever back, removing the pinion gear from the
    flywheel, the current is cut through the starter motor." (Engineering Mindset). "Once the engine starts, the
    key-operated switch is opened and the solenoid opens the contacts" (Starter solenoid).

## Unsure, and how it was resolved
- **Exact gear ratio:** tooth counts vary (e.g. 153/168-tooth GM flywheels, 9-12 tooth pinions) and many starters add
  internal reduction gearing (3.75:1 Chrysler 1962, Wikipedia; 4.4:1 typical high-torque, EngineLabs). No ratio is
  stated; the animation uses a 12-tooth pinion and a ring drawn with fewer, bigger teeth than real (labelled
  SIMPLIFIED). The internal reduction gearing is not shown.
- **Cranking speed:** MAHLE's 70-120 rpm is the minimum for self-sustained running; real cranking is often somewhat
  higher. Narration says "around a hundred"; no exact number on screen beyond "~100 RPM".
- **Current:** "hundreds of amps" only; no specific number for a given car.
- **Bendix inertia drives** (older design, pinion thrown out by inertia on a helix) are not covered; the video shows
  the common solenoid-shifted pre-engaged starter.
- **"Wreck it"**: overspeeding damages the armature (MAHLE: prevents the motor being driven too fast). The hook says
  "wreck it", not a specific failure.

## Model behind the animation
Engine crank speed: 0 -> ~100 rpm (cranking) -> fires -> races to idle. Pinion speed = crank speed x ring/pinion
ratio; motor armature speed = pinion speed while driving; when the engine overtakes, the clutch freewheels: pinion
follows the ring, armature drops back to its own free speed. Speeds shown as relative bars, animation slowed.

## Misconceptions avoided
- "The starter stays engaged while you drive": no, the pinion withdraws.
- "The starter turns the engine fast": it turns it slowly; the motor itself spins fast.
- "The solenoid is just a switch": it also moves the pinion.
