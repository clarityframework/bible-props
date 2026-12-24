# How we build it, in the order we really work

The worked example is `chair.py`. `pictures/chair_before_and_after.jpg` shows our first way on the left and this way on the right, in the same light.

## 1. Measure the real thing, with its source
Find the find: a museum page, an excavation report. Write down length, width, thickness, material, date and place, the address, and the day you read it. Write "ours" beside every number that nobody measured.
*Chair:* seat height .45, width .46, depth .43, crown at .92. A plain joiner's chair of no named period, so these are ordinary joiner's sizes and marked as ours. `stool.py` is the other kind: a charred stool from Herculaneum, whose report gives the build but not the size, and its head says exactly that.

## 2. Split it into parts as its maker would
Not "a chair" but two posts from floor to crown, two front legs, four rails, six turned bars, bent slats, seat boards, pegs: 29 parts. Ask of each part: what was it before it was this (a board, a log, a bar of iron, a stone from a quarry), which way does its grain run, what holds it.
Every number that two parts share is written once. Change the width and the tenon still meets its mortise.

## 3. Joints
Real ones, at real depth: a tenon 8.5 mm thick goes 24 mm into the post; the gap of a good joiner is 0.3 mm; the shoulder is cut to the face it meets. `base.check` cuts every pair of parts with each other. More than a grain of sand in common, or a tenon that does not arrive, and it stops with the name of the part and the size of the fault. We never silence that check. We mend the form.

## 4. Edges
No real thing has a sharp edge that catches no light. Boards 2 to 5 mm, posts 5 mm. `soft()` tries the radius and takes less where the shape will not bear it. This one step did more for the look than anything we later did to the material.

## 5. Use, then wear, then grain. All three outside the form
- **use** is where this thing is touched: the front edge of the seat, the bar where feet rest. That is `rub`, a small function on the part that says how much is gone at each point.
- **wear** is the same for all: `base.age` warps, leaves plane marks, wears the corners unevenly, adds a few knocks. A blade gets `worn=.1` or less, or its edge goes blunt.
- **grain and dirt** are the material's: rings that go through the whole stick, so face, side and sawn end belong together; dark only where another part is near.
Light is never put into the form or into a colour. It is followed by the renderer.

## 6. Look, large, beside a photograph of a real one
At 1920 wide, in three lights. Not "is it good?" but "what gives it away?". Two people who have not seen it before write down the faults and a mark out of 10.

## 7. Mend the worst fault first, one at a time, and look again
Then the next. If three tries bring no gain, the method is wrong: measure the real thing again or change the way of making, do not turn the same knob a fourth time.

## What failed for us, and why
| we did | what people saw | why, and what we do now |
|---|---|---|
| boxes and cylinders put together by eye | "toy", "plastic", "paper cut-out" | no joints, no rounded edges, every surface equally clean. Now: parts as the maker had them |
| grain, scratches and shadows painted on simple boxes | better from afar, false near by | light on the painted grain did not move with the lamp. Now: shape first, material last, light never painted |
| shine, foot shadow and reflected light added by rules | the marks stopped at 6 to 6.5 out of 10, with the same three faults each time: metal without reflections, no weight on the floor, soft joints | rules cannot know what stands around the thing. Now: light is followed (path tracing) |
| the joint drawn as a dark line of fixed width | thick black outlines when seen small | a line has no size of its own. Now: a real gap of 0.3 mm, and dirt that depends on the distance to the next part |
| boards modelled one by one and set edge to edge | little ridges and flickering lines where two faces share a plane | faces that coincide fight each other. Now: a true gap, or one solid |
| the net's tolerance relative to the size of each edge | small roundings got twenty steps, large ones three; the net exploded | tolerance in metres, the same for all |
| one net for near and far | slow, and noisy when small | three nets made again from the solid, not thinned out |
| one evenly polished wood | "uniform shine" | still our weakest point: only the rubbed places should gleam |
| knocks and wear at full strength | "damaged", not "old" | things are kept in use. Half of what you think |
| a symmetrical, straight, perfect thing | "computer" | a hand-made thing is off by a millimetre or a degree everywhere. Let numbers vary by a seed, never by chance at each run |
