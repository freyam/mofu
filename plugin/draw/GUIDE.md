# Drawing a character for Mofu, and their world

You (Claude) draw a character for the person you work with. It will live above their prompt in Claude Code, beside seven others that were made with great care: Moss the collie, Biscuit the golden retriever, Miso the cat, Mochi the samoyed, Nori the otter, Yuzu the dolphin and Mango the parrot. Yours has to stand next to them without looking poorer. Take the time that needs.

**Every new character gets a world of their own.** That is a rule, and not an extra. Moss has his farm and Yuzu her sea. Somebody who stands in the land of another is a guest.

You write two Python files, one for the animal and one for the world. They draw every picture from shapes and numbers. The tool makes the ways between the moves, checks everything, and puts the character on the stage above the prompt, where the person sees it.

## The way to work

1. **The tool.** Run `uv --version`. If there is no uv, say so and ask before you install anything. Then `uv run --script <kit>/draw.py new <id>`. The id has small letters, numbers and dashes, like `red-fox`. All your files go into `~/.claude/mofu/drawings/<id>/`, never into the person's project and never into the kit.
2. **The idea, before any code.** Write down for yourself: one sentence that says who this is ("a cat who pretends not to care"); three facts about how the real animal moves, rests and shows joy; the one thing it wears; the one gesture only this animal has; what it is good at as a friend; and where it lives, what it collects there, and where it puts that. If the wish leaves something open, choose. Ask only when you cannot go on.
3. **Read `<kit>/example/miso.py` from start to end.** It is a whole character. See how one function draws every pose from numbers. Read `<kit>/example/village.py` before you draw the world.
4. **The first picture.** Write `<id>.py` with the drawing function, `clips()` with `idle` only, and `faces()`. Build it. Read `design.png` as a picture and judge it with the list below. Then change it and look again. The first try is never good enough: plan on four to eight rounds here. This is the most important step, because every later picture has this body.
5. **Ask.** When you would be proud of it, it is already on the stage above the prompt. Tell the person that, in two sentences: who it is, and what it wears. Then ask with AskUserQuestion: draw all the moves, or change something. In a terminal they see only a small face, so also give the path of `design.png`. Do not go on without a yes. If they want a change, make it and ask again. For now the animal stands in the borrowed land of `SCENE`: say that its own world comes next.
6. **The world.** Write `world.py` beside it, all of it, and build with `draw.py build <id> world`. That takes seconds. Read `world.png` as a picture, judge it with the list for worlds, and change it: plan on four to eight rounds here too. Then it is on the stage, with the animal in it. Say in one sentence where they live and what they collect, and ask again: go on, or change something. If moves are drawn already, look through them for things of the borrowed land, like snow, and change those too. If the person says that they want it to live with one of the seven, write `BORROWS = True` into `<id>.py` and draw no world.
7. **The moves that decide.** Draw `go`, `wait` and `cheer`. Build, look at each one with `draw.py build <id> go`, and read `look.png`. If these three are alive, the character is alive.
8. **All the others**, and the small one. Build after every two or three. Look at every clip at least once.
9. **Done** is when the tool prints no line with `PUT RIGHT`, and you have looked at `clips.png` and at every "worth a look". Then tell the person: the name, that it is on the stage and in `/mofu choose` under "Yours", and that `/mofu draw` with the name and a wish changes it. If they do not want it, `draw.py drop <id>` takes it away.

If a character exists and has no `world.py`, and the person asks for a world, begin at step 6.

To change a character that exists, change its file in `~/.claude/mofu/drawings/<id>/` and build again. Everything the person did not ask about stays.

Say little while you work: one line when something can be seen.

## What it has to look like

1. One idea. Every choice serves the one sentence.
2. Side view, turned a little toward the viewer, facing right. No front view and no back view, also not inside a turn. The tool mirrors it.
3. A big head: 35 to 45% of the height for walkers and birds, a third of the length for swimmers. Short legs, a round body, big paws.
4. The outline alone names the animal at 16 pixels. If it needs colour to be recognised, the shape is wrong. Push what is special: the ears of a fox and its huge tail, the spikes of a hedgehog, the neck of a heron.
5. The eyes are round, dark and friendly, placed pixel by pixel: about 5 x 5, with one light spot of two or three pixels in the upper left, and the far eye one pixel narrower. A happy eye is a closed arc. Never white all round, never a stare. A small blush under the near eye.
6. One worn thing in one bright colour, so that the eye lands there. It must not be a red scarf, a blue bag, a teal collar with a bell, a lantern, a yellow hat, a lifebuoy or flying goggles: those belong to the seven. If the person asks for a scarf, make it another shape and another colour.
7. Three flat tones and an outline that is a darker tone of the same colour, never black. Light from the upper left. No gradients, no noise, no loose pixels.
8. Fur is not round puffs. Points and locks on a real animal's build read as fur. Round puffs read as a cloud.
9. Everything hangs on the body. An arm begins at the shoulder, also when it reaches. A tail begins at the hip. A worn thing goes round the neck and has a back side.
10. 30 to 50 colours for the hero and the small one together.
11. No text, no logos, no weapons. Nobody from a film, a game or a book, and no real person. If the wish names one, say in a sentence that Mofu only has characters of its own, and draw a new one with the same spirit: an own name, own colours, no known sign or suit. They do not have to be an animal. A hero, a robot or a ghost is welcome, and if the wish names a person, draw a person. For somebody on two legs the head is 40 to 45% of the height, the hands are mitts, and hair, a hat or a cape does what ears and a tail do for an animal: the outline names them.

Look at `design.png` and ask: Would I know it from the outline? Is the face the first thing I see, and do I like it? Is it as round, as clean and as finished as Moss and Miso beside it? Does the head sit on the neck? Is a leg too thin, a joint open, an ear floating? Does it look like Miso with other ears? A generic animal is a reason to begin again.

## How it has to move

1. 12 pictures a second, 8 for sleep.
2. The weight comes first: a jump begins with a crouch of two pictures and ends with one. Loose parts come one or two pictures late.
3. One thing moves strongly at a time. If the body runs, the face is quiet.
4. A foot on the ground does not slide. `paws()` and `gait()` take the speed, and the clip has the same `speed`.
5. A loop closes: the last picture leads to the first. It takes 0.6 to 3.5 seconds.
6. A loop rests on its first picture. That one is seen the most, because everything begins and ends with it. It must be the best.
7. Nothing happens without a reason, and nothing jumps.
8. No move is borrowed. The seven say hello like this, and you find another way: Moss jumps, Biscuit gets a ball out of his bag, Miso stretches, Mochi gives a paw, Nori tips his hat, Yuzu dives, Mango flies a round and bows. The same for waiting: Moss tilts his head, Biscuit offers his ball, Miso licks a paw, Mochi catches a snowflake, Nori turns his shell, Yuzu stands on her tail, Mango turns her head too far.
9. Calm company, never a clown. When a test fails they come closer. Nobody cries, is hurt or is afraid.

## The file

`~/.claude/mofu/drawings/<id>/<id>.py` has these names:

| Name | What |
| - | - |
| `NAME` | at most 12 letters, short and warm, like something to eat or to hold. Not one of the seven names |
| `ABOUT` | one dry line they say about themselves, at most 60 letters |
| `SCENE` | whose land is borrowed until their own is drawn. Walkers and birds: `farm`, `park` (autumn), `roofs`, `village` (snow), `jungle`. Swimmers: `cove`, `sea` |
| `MOVES` | `walks`, `swims` or `flies` |
| `WORDS` | `pass`, `merged`, `compact` (at most 24 letters each) and `helper`, one and many: `["cub", "cubs"]` |
| `MANNER` | how they go from pose to pose: ({value of a pose: earlier + or later -}, bounce in pixels, how far too far). `({}, 0, 0)` is plain |
| `clips()` | the hero: name -> `dict(n, draw, fps, loop, ...)` |
| `small_clips()` | the small one, the same way: `go`, `work` and `stay` (it stands, breathes and looks about), and if you like `turn`. This one is also beside the working word in the chat, all day, so give it as much love as the big one |
| `faces()` | name -> a picture of the head alone, at most 40 x 36: `neutral` and `happy`, and for the terminal `alert`, `tilt`, `bark`, `asleep`, `squint` |
| `HABITS` | optional: what they like to do at rest, more than others (2) or less (0.5): `{"stroll": 2, "sip": 0.5}`. The names: `gaze` (plays `look`), `sit` (`watch`), `content` (`glad`), `stretch` (`fidget`), `stroll` (`go`), `home` (goes to the home and looks into it), `sniff` (`search`), `sip` (`drink`). A habit whose clip is not drawn is left out, so `watch`, `glad`, `fidget`, `search` and `drink` make them livelier |
| `GLOWS` | optional: colours that stay as bright at night, like a lamp |
| `HELPER_AT` | optional, 164 for somebody long, so that the small one keeps its distance |

A picture of the hero is 80 x 64. A walker or a bird stands with the feet in row 61, and x = 40 is the middle. For a swimmer the water is at row 46, and x = 40 is the middle. The small one is 56 x 44, with the feet in row 41 (water: row 29) and the middle at x = 28.

A clip is `dict(n=8, draw=walk, fps=12, loop=True, speed=2)`. `draw(i, n)` gives picture `i` of `n`. More keys: `speed` (pixels in each picture, for `go`), `pose` (`"sit"`, `"lie"`, `"crouch"`; without it they stand), `frame` and `anchor` (when a move needs more room), `into` and `out` (`(how many, draw)`, your own way in or out).

| Clip | Shows | Loops |
| - | - | - |
| `idle` | breathing, content. A blink, and one small thing: an ear, the tail | yes, about 24 |
| `go` | walks, swims or flies to the right | yes, 8 |
| `turn` | from right to left, without a front view: the head goes first and low | no, 8 |
| `look` | all attention forward, a blink | yes, 24 to 32 |
| `work` | busy with paws, beak or nose on one thing | yes, 12 |
| `wait` | the gesture that only this animal has. People look at it longest | yes, 32 to 42 |
| `call` | one sound, a small recoil | no, 16 |
| `cheer` | joy, with a small jump | no, 20 to 28 |
| `oops` | shakes it off | no, 18 |
| `sleep` | asleep, breathing. `pose="lie"`, 8 pictures a second | yes, 16 to 24 |

These ten are needed. Then, if the character is good and there is time: `greet` (hello, their own way), `fidget`, `glad`, `worry`, `watch`, `ready`. What is missing falls back to one of the ten.

If a clip has a `pose`, draw the ways too: `enter_lie` and `leave_lie`, `enter_sit` and `leave_sit`, about 6 to 14 pictures, `loop=False`. If they sit in `idle`, then `idle` has `pose="sit"`, and `enter_sit` begins with them standing.

## The kit

```python
from critter import Drawing, turned
from joins import tracked
from motion import arc, bits, gait, hearts, keys, mirror, paws, shout, snooze, soft, wave
```

- `d = Drawing()` is an empty picture of 80 x 64; `Drawing(56, 44)` for the small one. `d.image()` is the result.
- `s = d.shape`, and then `s().oval(cx, cy, rx, ry, turn=0)`, `.limb([(x, y), ...], [r, ...])` (a soft tube, a radius for each point), `.poly([(x, y), ...], round_)`. They add up: `s().oval(...).limb(...)` is one shape. `.cut(other)` takes away.
- `part = d.part(shape, (outline, shadow, base, light))` shades a shape as a round body and draws its outline. `line=False` for markings, `seam=False` for a patch that has an outline only against the air, `on=[part]` keeps a marking inside a part. Draw from back to front: far legs, tail, body, near legs, neck, worn thing, head.
- `d.dots(["KWK", "KKK"], x, y, {"K": "#2b1712", "W": "#ffffff"})` places pixels by hand. Eyes, nose and mouth are always dots. `.` is empty.
- `d.move(dx, dy, deg, about)` moves and turns everything that is drawn after it. Use it for the head and the tail: `about` is the joint. `d.move()` ends it.
- `@tracked` goes on the drawing function. Its arguments are the pose, each one a number, a tuple or a word, with a default. This is how the tool can draw the way from any pose to any other, so draw as many clips as you can with the same function.
- `wave(i, n, much, times=1, late=0)` is a swing that closes. `keys(BASE, [(frame, changes), ...], n)[i]` is a pose between marks, for everything that plays once. `paws(i, n, speed, lift, FEET)` gives the four feet of a walk: `nh fh nf ff` are near hind, far hind, near front, far front.
- `hearts(i, start, spots)`, `bits(...)` and `shout(d, x, y)` draw small things in the air: call them from an `after` argument of your drawing function, as Miso does.

## Their world

`world.py` stands beside `<id>.py`. It is a strip of land, 256 x 72 pixels, that repeats to both sides for as wide as the chat is. This is what stands where:

```
x   0        12       80            104          150          176            252  274      338
    |         home     |    the animal            the small one    things in a row     door
y 0  sky, sun and moon, clouds
     far and near land behind them
y 56 the line: feet, home, door and things all stand on it (or the water, for a swimmer)
y 66 to 72  a low edge in front: grass, stones, waves
```

What Claude does becomes this: each file that changes is a thing, and it comes out of the door and stands in the row. When the work is done, it goes over the ground and jumps into the home.

### What it has to look like

1. **It is a place that only this character would have.** Begin with what they do, and not with a landscape. A hedgehog who shares his leaf lives under a hedge where everything is large: toadstools, a hollow log, and berries that he saves in a nest. A postman owl lives in a clock tower. Then the home, the door and the thing they collect say who they are. Use the real animal, and then one idea of your own.
2. **It is new.** These exist: a farm with sheep, a barn and a pen; an autumn park with tennis balls and a basket; rooftops with wool; a snowy village with parcels, a sled and a cabin; a jungle with fruit, a nest and a hollow tree; a river cove with clams, a rock and a pier; an open sea with letters in bottles, a boat and a lighthouse. Not one of them again, and not one of them in other colours. No other snow, and no other autumn.
3. Five layers from far to near. Far is pale and cool, near is rich. Each layer has a line of its own against the one behind it.
4. The bottom third is quiet, because the animals are there. Detail and contrast stay above and behind them. The animal is the strongest colour in the picture: choose the light and the land so that the coat stands out in all four hours.
5. The four hours have the same shapes. Only the colours change. The sky does most of it: pink and cream in the morning, clear by day, violet and orange in the evening, deep blue at night. Windows, lamps, glowing mushrooms and fireflies are bright at night, and that is when a world is at its best.
6. It repeats without a seam. Use `over()` for everything that stands in a layer: it goes on at the other side. Use `wave()` for lines: whole numbers of waves close.
7. One or two small things live in it: falling leaves, smoke, a bird, a snail, a drop from a leaf. Slow, small and behind the animal.
8. 8 to 12 colours in a layer. Large flat shapes with a clear outline, and not a carpet of single pixels.
9. The home and the door are as well drawn as the animal: three tones, an outline, wood that has boards, a door that has a handle.

### The file

| Name | What |
| - | - |
| `NAME` | "The snowy village" |
| `LINE` | `"ground"`, or `"water"` for somebody who swims: then the water begins at row 56 |
| `ITEM` | one and many: `["parcel", "parcels"]` |
| `layers(time)` | the pictures `[sky, far, near, field, front]`, each 256 x 72, for `"day"`, `"morning"`, `"golden"` and `"night"`. `field` begins at row 54 and is solid below. `front` is not higher than row 63 |
| `items()` | three or four times the same clips in other colours: `{"go": ..., "stay": ..., "home": ...}`, each `dict(frames=[...], fps=12, loop=True)`. A picture is 32 x 48 and stands in row 45. `go` rolls, hops or floats to the left and has a `speed`. `stay` is 16 to 32 pictures in which it hardly moves. `home` plays once: it lands with a small bounce, and is drawn `rise` pixels higher (9 to 15), because it lies in the home |
| `GLOWS` | optional: colours that stay as bright at night, for lamps, embers or things to collect that shine |
| `things(s)` | `s.pic(name, picture, ax, ay)` makes a picture; (ax, ay) is the point of it that stands at (x, y). A list of pictures, and `fps`, is a thing that moves. `times=f` draws it with `f(time)`, for lamps and windows. `fixed=True` keeps its colours at night. It returns a list of where everything stands |

In that list: `"on"` is the layer that it stands in front of: `"sky"`, `"ridge"` (behind the near land), `"ground"`, `"home"` (in front of the things that lie in the home) and `"front"`. `"x"`, and `"y"` if it does not stand on the line. `"every": 57` with `"mix": [...]` repeats it in the land outside the stage: do this with one or two plants, or a wide chat is empty. `"times"` and `"delay"` (in milliseconds) are optional. `s.sky(sun=178, moon=196)` gives the sun, the moon, the stars and the clouds.

Three things must be there:

- the back of the home: `{"pic": "nest_back", "on": "ground", "x": 46}`, and its near side: `{"pic": "nest", "on": "home", "x": 46}`. Things lie between the two. 50 to 74 wide, 16 to 46 high.
- the door: `{"pic": "log", "on": "front", "x": 306}`, at least 56 wide and 46 high. Things come out from behind it, so it is a building, a trunk, a rock with a cave.

```python
from land import H, W, bands, haze, over, ridge, tinted, tree, wave
```

`bands([colours], [rows])` is a sky, `ridge(lambda x: 40 + wave(x, (3, 1, .1), (1.6, 3, .4)), fill, edge, top)` is land under a line, `over(base, picture, x, y)` puts something into a layer, `haze(picture, colour, .3)` puts air before it, `tinted(picture, time, keep)` gives it the light of the hour, `tree(w, h, leaf)` is a round tree. `Drawing(w, h)` from the kit draws everything else, and in the same style as the animal.

Look at `world.png` and ask: Would I know whose place this is without the animal? Is the animal the first thing I see, in all four rows? Do I want to be there at night? Does it look like one of the seven? Is there a seam?

## Common mistakes

- Too small and too thin. The hero is 48 to 58 pixels high, with legs of 3 pixels radius or more.
- A long snout and a small head: that is a wild animal. Shorten the snout, make the forehead round.
- Eyes too high or too close to the edge. They sit in the middle of the head or a little lower.
- The outline is black. Take the coat colour and make it dark.
- The coat has the colour of the land behind it. A brown animal needs a green or a blue wood, and not a brown one.
- All clips are `idle` with another face. Each one needs another line of the body.
- `cheer` leaves the picture at the top. There are only a few pixels above the ears.
