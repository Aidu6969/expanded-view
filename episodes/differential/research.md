# How a differential actually works: research

Researched 2026-12-09. Every claim in the narration maps to a fact below.

## Facts stated in the video
1. **In a turn the outer drive wheel has to rotate faster than the inner one (it covers more ground).**
   Wikipedia, "Differential (mechanical device)": "the differential allows the outer drive wheel to rotate faster than
   the inner drive wheel during a turn."
   https://en.wikipedia-on-ipfs.org/wiki/Differential_(mechanical_device) ; HowStuffWorks, "How Differentials Work":
   "The inner wheel rotates slower than the cage, while the outside wheel spins faster."
   https://auto.howstuffworks.com/differential2.htm
2. **"About two and a half meters farther in a ninety-degree turn, no matter how tight the corner."** Geometry: the two
   rear wheels follow concentric arcs whose radii differ by the track width w, so over a turn angle θ the outer wheel
   rolls θ·(r + w) − θ·r = θ·w farther, independent of r. For θ = 90° (π/2) and a midsize sedan's rear track of
   1,600 mm (2025 Toyota Camry Ascent: front 1,590 mm, rear 1,600 mm,
   https://www.carexpert.com.au/toyota/camry/2025/dimensions): π/2 × 1.60 m = 2.51 m. Narration says "about two and a
   half meters" and "a midsize sedan". Assumes the wheels roll without slip on a constant-radius arc (the on-screen
   counters are computed from that geometry; the arc radius shown is illustrative).
3. **Driveshaft -> small input pinion -> big ring gear (final reduction).** HowStuffWorks p.2: "Since the input pinion
   is a smaller gear than the ring gear, this is the last gear reduction in the car." The model uses an 11:41 tooth
   pair (3.73:1, a common final drive) for the on-screen rotation; not stated in narration.
4. **Ring gear is attached to the case (carrier/cage); spider gears sit on a pin (cross-shaft) fixed in the case and
   mesh with two side gears, which are splined to the two axle shafts.** EngineerFix, "How does an open differential
   work?": "The side gears are splined directly onto the ends of the two axle shafts"; spider gears rotate "on their
   own axis, or cross-shaft, inside the case." https://engineerfix.com/how-does-an-open-differential-work/ ;
   HowStuffWorks p.2 ("The input pinion is turning the ring gear and cage").
5. **Driving straight, everything turns together and the spider gears do not spin on their pin.** EngineerFix: "The
   spider gears do not spin on their own axis; they remain fixed relative to the case." HowStuffWorks p.2: "both side
   gears are effectively locked to the cage."
6. **In a turn the spider gears spin on their pin; the inner side gear slows and the outer one speeds up by the same
   amount.** EngineerFix ("forces the meshing spider gears to begin rotating on their own axis"); HowStuffWorks p.2
   ("the pinions in the cage start to spin as the car begins to turn ... The inner wheel rotates slower than the cage,
   while the outside wheel spins faster"). Wikipedia: holding the drive shaft and turning one wheel makes the other
   turn "in the opposite direction by the same amount".
7. **The carrier always turns at the average of the two wheels.** Wikipedia: "The rotation of the ring gear is always
   the average of the rotations of the side sun gears."
8. **An open differential gives both wheels the same torque.** HowStuffWorks p.3 ("The open differential always applies
   the same amount of torque to each wheel," https://auto.howstuffworks.com/differential3.htm); EngineerFix ("input
   torque is always split equally between the two axle shafts"); Wikipedia ("always supplies close to equal torque to
   each side").
9. **One wheel on ice: it spins at twice the carrier speed while the other sits still, getting only the small torque the
   ice can hold.** From fact 7: if one wheel is at 0, the average rule gives the other 2x the carrier. Torque part:
   HowStuffWorks p.3 ("the wheel with good traction is only getting the very small amount of torque that can be
   applied to the wheel with less traction"); Wikipedia ice example ("the torque that is applied to the side that is on
   asphalt is limited to this amount"); EngineerFix ("the differential continues to send only that minimal amount of
   torque to the high-traction wheel").
10. **That is why limited-slip differentials exist** (they bias torque toward the wheel with grip). Wikipedia
    "Limited-slip differential" (https://en.wikipedia.com/wiki/Viscous_LSD, search result); also queued as our
    next topic. Narration only says it "exists" for this reason.

## Visual simplifications
- Top-down hook: illustrative car and corner; wheel-distance counters computed exactly from the arc geometry
  (rear track 1.6 m, centre radius 6 m).
- Diff drawn with two spider gears (many cars have two, heavy-duty ones four), bevel teeth as lines, no hypoid offset.
- Speeds/torque bars are illustrative (labelled), but obey the model: carrier = (left + right) / 2, torques equal.
- Animation slowed.

## Misconceptions avoided
- Not "the differential sends power to the wheel with grip": an open diff does the opposite (equal torque, so the
  slipping wheel sets the limit).
- Not "one wheel gets all the power": both get the same torque; the spinning wheel just takes all the *speed*.
- The difference in distance is not about the corner being tight; for a given turn angle it depends only on track width.
