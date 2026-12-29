# How a limited slip differential actually works: research

Researched 2026-12-29. Every claim in the narration maps to a fact below. Builds on `episodes/differential/research.md`
(open-diff facts re-used here are re-cited).

## Facts stated in the video
1. **One wheel on ice and an open-diff car can go nowhere; an open diff gives both wheels the same torque, so the wheel
   on dry road only gets what the ice can hold.** HowStuffWorks, "How Differentials Work" p.3: "The open differential
   always applies the same amount of torque to each wheel" and the wheel with good traction "is only getting the very
   small amount of torque that can be applied to the wheel with less traction." https://auto.howstuffworks.com/differential3.htm
   Wikipedia, "Limited-slip differential": with an open diff "the slipping or non-contacting wheel will receive the
   majority of the power". https://en.wikipedia.org/wiki/Limited-slip_differential
2. **"Everyone says a limited slip sends power to the wheel with grip."** The common description, e.g. J.D. Power: "The
   limited slip differential (LSD) distributes the wheel's torque and gives it to the one with more traction."
   https://www.jdpower.com/cars/shopping-guides/how-a-limited-slip-differential-works . The video does not call this
   false in its result (on ice the grip wheel does get more); it corrects HOW: the mechanism cannot sense grip, it reacts
   to a speed difference (fact 6).
3. **A clutch-type LSD adds a stack of plates (clutch pack) behind each side gear.** J.D. Power: "behind each
   differential side gear, a clutch pack of discs is located." Wikipedia: "The clutch type has a stack of thin
   clutch-discs" (the stack may be on both shafts or only one; we show both, the common Salisbury/ramp layout).
4. **Half the plates are locked to the axle, half to the case.** Wikipedia: half of the discs "are coupled to one of
   the drive shafts" and half to the spider-gear carrier (case). Street Machine (Ford 9-inch Trac-Lok): friction plates
   "splined onto the clutch hub" which is "splined onto the ... axle"; the intermediate steels have "ears, that engage
   semi-circular cut-outs" in the case. https://www.streetmachine.com.au/features/tech-how-nine-inch-limited-slip-diff-works
5. **Springs squeeze them together (preload).** HowStuffWorks p.4: "The spring pack pushes the side gears against the
   clutches, which are attached to the cage." https://auto.howstuffworks.com/differential4.htm ; Wikipedia: "spring
   loading to provide some small torque" with little or no input torque; Street Machine: springs apply "preload to the
   plates".
6. **It feels slip, not grip: the clutches only act when one wheel turns faster than the other (and than the case).**
   HowStuffWorks p.4: "The only time the clutches step in is when something happens to make one wheel spin faster than
   the other." Wikipedia: an LSD "limits the maximum difference between the two shafts". Street Machine: "friction in
   the clutch pack limits the amount of slip that can occur" whenever the axle and case turn at different speeds.
   Case speed = average of the two wheels (Wikipedia, "Differential (mechanical device)": "The rotation of the ring gear
   is always the average of the rotations of the side sun gears."), so the ice wheel at 2x case, the stopped wheel at 0.
7. **That friction hands torque to the slower wheel.** Wikipedia: Trq1 = ½ Trq_in + ½ Trq_d "for the slower output",
   Trq2 = ½ Trq_in − ½ Trq_d "for the faster output"; "torque is reduced to the slipping wheel and provided to the
   slower wheel". HowStuffWorks p.4: "The torque supplied to the wheel not on the ice is equal to the amount of torque it
   takes to overpower the clutches."
8. **On ice the slower wheel is the one with grip, so the car pulls away.** HowStuffWorks p.4 stuck-wheel example: the
   other wheel still gets enough torque and the car moves forward, though not with its full power.
9. **In many designs ramps in the case squeeze the plates harder with throttle: more throttle, more lock.** Wikipedia
   (Salisbury/ramp type): input torque pushes the pinion cross shaft up ramps, compressing the clutch stack; "The more
   the clutch stack is compressed, the more coupled the wheels are." J.D. Power: torque-sensitive; "the load on the
   clutch pack increases". Narration says "in many designs" because not every clutch LSD uses ramps.
10. **In a corner the slower wheel is the inside one; it gets the extra torque and the nose can push wide.** Wikipedia:
    in cornering "the inside wheel will receive more torque than the outside wheel, which can result in understeer."
    Ramsey (track engineer blog): a clutch LSD "transfer[s] torque to the inside wheel" in a corner.
    https://www.ramseyethetrackguy.com/2016/10/limited-slip-differentials-basics.html

## Visual simplifications
- Rear section is schematic: case cut in half, two spider gears on one cross pin, bevel teeth as marks, plates far
  thicker than real, pinion hidden behind the case. Springs drawn between the side gears (Posi/Trac-Lok style).
- Speed tiles obey the bevel rule (case = average). Torque bars are illustrative units: ice limit 1.0, clutch friction
  3.2; slower wheel = ice + clutch (fact 7). Plate marks scroll with the part each plate is locked to.
- Ramp inset is an "unrolled" schematic with 45-degree ramps; lift and spread exaggerated.
- Top-down corner is illustrative (understeer path exaggerated). Animation slowed; sounds synthesized.

## Misconceptions avoided
- Not "it senses which wheel has grip": it reacts to speed difference / input torque only.
- Not "it locks the axle": a clutch LSD limits slip; it slips once the clutch torque is overcome.
- Not every LSD has ramps (some rely on gear separation force and springs), hence "in many designs".
- Torsen / viscous / electronic LSDs not covered; the video says "a clutch type".
