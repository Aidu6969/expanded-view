# Research: how a bike (rear) derailleur works

Sources
- [PT] Park Tool, "How A Rear Derailleur Works": https://www.parktool.com/en-us/blog/repair-help/how-a-rear-derailleur-works
- [WD] Wikipedia, "Derailleur": https://en.wikipedia.org/wiki/Derailleur
- [CN] Cyclingnews, "How does a rear derailleur work?": https://www.cyclingnews.com/features/how-does-a-rear-derailleur-work
- [SB] Sheldon Brown / Harris Cyclery, rear derailers: https://www.sheldonbrown.com/harris/derailers-rear.html
- [ST] Singletracks, "Teeth, Ramps, and Link Plates: How Modern Bike Shifting Works from Chain to Cog": https://www.singletracks.com/mtb-gear/teeth-ramps-and-link-plates-how-modern-bike-shifting-works-from-chain-to-cog/
- [HG] Wikipedia, "Hyperglide": https://en.wikipedia.org/wiki/Hyperglide

## Facts the video states
1. **A derailleur moves the chain from one sprocket (cog) to another; the shifter controls it through a cable.**
   "Changing the cable tension moves the chain-guide side to side, which derails the chain onto a different sprocket." [WD]
2. **The rear derailleur hangs under the cassette and carries a cage with two pulleys**: the upper guide (jockey)
   pulley and the lower tension pulley, the chain running through them in an S. [WD] [PT]
3. **A parallelogram linkage moves the cage sideways while keeping it parallel to the cogs.** [PT] [CN]
   "The body is a parallelogram hinged at each corner" and the cable clamps across it, so shortening the cable
   pulls the body sideways. [CN]
4. **Cable pull moves it inward, toward the bigger cogs; a return spring pulls it back toward the smallest cog.**
   Standard (high-normal) derailleurs are "pushed by a spring toward the highest (smallest) sprocket, and the
   shift cable pulls them toward the lowest sprocket." [SB] Pulling the cable moves the derailleur "inward, toward
   the largest cogs". The parallelogram is sprung to oppose the cable. [CN] [PT]
5. **Each click = a set amount of cable / one cog.** Indexed shifters "use a detent or ratchet to stop the
   derailleur at set positions" (Shimano popularised indexing in 1985). [WD] The narration says "a set length of
   cable", meaning the shifter's indexed step, not that every step is the same number of millimetres.
6. **The guide pulley only lines the chain up; the cog does the catching.** The upper jockey wheel guides the chain
   toward the new sprocket as the parallelogram moves [CN] [PT]; on modern cassettes shift ramps and specially
   shaped/timed teeth guide the chain up onto the next larger cog ("creating shift ramps was really the name of
   the game"; Hyperglide's ramps plus teeth of varying height and timing let the chain catch the new cog). [ST] [HG]
   The derailleur's pulley never touches the cogs (there is a set gap between the guide pulley and the sprockets,
   adjusted with the B-tension screw). [PT]
7. **You have to keep pedaling to shift**: "Derailleurs need the chain to be in motion to shift, which normally
   means the rider is pedalling." [WD]
8. **A bigger cog needs more chain; the sprung cage takes up slack on smaller cogs.** The rear derailleur's second
   job is "taking up chain slack when the chain moves to a smaller sprocket"; the cage is spring-loaded and sprung
   toward the rear of the bike to keep the chain under tension. [WD] [CN]

## Animation model (what is computed, not drawn by hand)
- Cog pitch radius = teeth x 12.7 mm / (2 pi) (1/2-inch chain pitch), 8 cogs 11-13-15-17-19-22-25-28 T.
- Side view: the chain loop (cog -> chainring -> tension pulley -> guide pulley -> cog) is solved as tangent lines
  plus wrap arcs; the cage angle is SOLVED every frame so the loop length stays constant. On a smaller cog the
  cage swings back (toward the rear), matching fact 8.
- Rear view: parallelogram with equal links; the moving body's lateral position is set by the link angle; the cable
  runs on the diagonal that shortens as the body moves inward, the spring on the diagonal that stretches.
- Shift close-up: links between the chain's entry and a ramp point on the bigger cog ride on the bigger cog; the
  ramp turns with the cog, so the wrap on the bigger cog grows only while the cog turns (fact 7).
- Simplifications (said in the description): one derailleur style, the cage pivot drawn at the guide pulley, the
  rear view's lateral spacing exaggerated, animation slowed.

## Misconceptions avoided
- "The derailleur lifts/pushes the chain onto the gear": it only moves the chain sideways; the cog's ramps/teeth
  lift it. We do not claim the derailleur never contacts the chain.
- Low-normal (Rapid Rise) derailleurs spring the other way [SB]; the video shows the standard high-normal type and
  says "the spring pulls it all back" (toward smaller cogs) only for that type.
- We don't say every click pulls the same millimetres (shifter/derailleur ratios vary by system).
- No brand names on screen; no claims about years beyond the description.
