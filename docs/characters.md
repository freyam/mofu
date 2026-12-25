# The character system

To make a character of your own, start with [draw your own](draw-your-own.md). This page is the full design.

Status, 2026-12-22: the engine, the two files and all seven pairs of day one are built. `/mofu draw` lets Claude make a new one with the kit in `plugin/draw`, and its checker does most of section 8.1.

Moss is a character. This document says what every character and every scene must be, so that any character works in any scene, all of them look like one family, and a stranger can make a new one that fits.

There are two files. A character file holds who you see. A scene file holds where they live and what they work on. The engine holds what happens and when. It never knows that Moss is a dog.

## 1. What the engine knows

The engine turns a Claude Code session into moments. A moment asks the character for an action and the scene for an event. It uses these words and no others.

| Word | Meaning | On the farm |
| - | - | - |
| hero | the character | Moss |
| helper | a small version of the hero, one for each subagent | the pup |
| item | one for each file Claude changes | a sheep |
| home | where finished items go | the pen |
| door | where items and helpers come from | the barn |

The hero and the helper are in the character file. The item, the home and the door are in the scene file. A dolphin on the farm brings her calf, and she still looks after sheep.

## 2. Taste

### 2.1 What a character looks like

1. One idea per animal. Before drawing, write one sentence: "a cat who pretends not to care". Every choice serves it.
2. Side view, turned a little toward the viewer, facing right. The engine mirrors it. No full front face and no back view, also not inside a turn.
3. A big head: 35 to 45% of the height for walkers, and a third of the length for swimmers. Short legs, round body, big paws or fins.
4. The eyes smile. Two states are enough: open, dark with one light pixel, and a closed arc. Never a stare with white all round.
5. The silhouette alone names the animal at 16 pixels. If it needs colour to be recognised, the shape is wrong.
6. One worn thing in one bright colour, and no two characters wear the same thing. It says who they are: Moss has a scarf, the golden has a bag with things to give away. It is where the eye lands.
7. Fur, feathers and skin are three flat tones and an outline in a darker tone of the same colour. Light comes from the upper left. No gradients, no black outlines, no noise.
8. At most 56 colours for a walker and the helper together, with small effects and things they carry. A swimmer gets 72, because the part under water needs its own, and so does the bird, because she is all colours. At most 48 in one strip. (Moss has 31, the golden 50, the cat 53, the samoyed 46, the otter 71, the dolphin 54, the bird 63.)
9. No text, no logos, no weapons, no real or fictional character that belongs to someone else.

### 2.2 How a character moves

1. 12 frames a second. Only 8 for sleep.
2. The weight comes first. A jump starts with a crouch of 2 frames and ends with one.
3. Loose parts follow. Ears, tail, scarf and fins arrive 1 or 2 frames after the body.
4. Squash and stretch stay under 10%.
5. One thing moves strongly at a time. If the body runs, the face is quiet.
6. A foot on the ground does not slide. The clip says how many pixels it travels in each frame, and the engine moves it at exactly that speed.
7. Loops close without a jump, and take 0.6 to 2.7 seconds.
8. Every loop rests on its first frame. That frame is seen the most, because everything begins and ends with it. It must be a good picture.
9. Every animal has one gesture of its own. Moss tilts his head. The otter turns a shell in his paws. It is used for waiting, where people look longest.

### 2.3 How a character feels

Calm company, never a clown. They react to news and are quiet between. A failed test gets concern, not mockery. Nobody cries, is hurt or is afraid.

Words are short and dry. Moss says "That'll do." Each character has its own version, at most 24 letters. The panel shows no words at work: they are in the demo, and in the text that a screen reader reads for the picture.

### 2.4 What a character stands for

Every character carries one good human value, and shows it in what they do. It is never said in words. The value has one picture of its own, the value moment, with the helper in it, and the same care shows in small things: how they wait, and what they do with the last item.

| Character | Value | The value moment |
| - | - | - |
| Collie | responsibility | does not rest until the last sheep is in |
| Golden retriever | generosity | gives the pup the ball he likes best |
| Samoyed | warmth | lies down so that the small one is out of the wind |
| Orange cat | quiet care | says he does not care, and keeps his tail round the kitten all night |
| Otter | holding on | lets go of his shell only to hold the small one on his belly |
| Dolphin | nobody is left behind | gives the tired calf her lifebuoy and pushes it home |
| Bird | courage | holds a wing over the chick and sings first when it is still dark |

The user is never the one who failed. When a test fails, the character comes closer. When the user has been away, the character is glad and does not complain.

### 2.5 What a scene looks like

1. Quiet at the bottom third, where the animals are. Detail and contrast stay above and behind them.
2. The hero must be the darkest or the most colourful thing in the picture. A white samoyed in white snow needs a blue shadow behind him.
3. Five layers from far to near. Far is pale and cool, near is rich.
4. Four times of day from the same pictures, by colour table only.
5. It tiles. The panel can be any width, so the land must repeat every 256 pixels without a visible seam.
6. Items stand in a row without covering each other's faces.

## 3. The stage

Every scene is 256 x 72 pixels. The hero acts between fixed marks, so any character fits any scene.

```
x   0        66       90            150       176            252  280    338  256+
    |  home  |        |    hero     |         |    items     |    |  door  |  more land
y 0  ---------------------------------------------------------------------------
     sky, far layers
y 56 ----------------------- the line -------------------------------------------
y 72  near layer
```

The line is at y 56. A walker's feet, a floating otter's waterline and a perched bird's toes are all on it. A character file names its anchor pixel, and the engine puts the anchor on the line.

| | Frame | Hero height at rest | Anchor |
| - | - | - | - |
| hero | 80 x 64 | 38 to 50 pixels (a swimmer: 24 to 40) | 40, 61 |
| helper | 56 x 44 | 60 to 70% of the hero | 28, 41 |
| item | up to 56 x 48 | 24 to 34 pixels | 28, 45 |
| home, door, props | up to 64 x 56 | | bottom, on the line |

A swimmer may draw below its anchor. That is the part under water, in four blue tones, with a light line where the water is. The otter's anchor is 40, 46.

## 4. Any character in any scene

A character says how it moves: `walks`, `swims` or `flies`. A scene says what its line is: `ground` or `water`.

| | ground | water |
| - | - | - |
| walks | as drawn | the scene lends a raft |
| swims | the scene lends a tub on wheels | as drawn |
| flies | as drawn | as drawn |

The raft and the tub are an idea and not built yet. Today everybody lives in the scene that their file names, or in a scene of their own, and `/mofu draw` makes sure that the two fit.

## 5. The clips

### 5.1 Hero: 10 required

| Clip | Shows | Loop | Used when |
| - | - | - | - |
| `idle` | breathing, content | yes | nothing happens |
| `go` | travels, with its speed | yes | between marks |
| `turn` | right to left, without the front face | no | direction changes |
| `look` | all attention forward | yes | Claude thinks, reads, searches |
| `work` | busy with paws, beak or nose | yes | Claude edits files or runs commands |
| `wait` | the gesture of this animal | yes | Claude needs you |
| `call` | one sound, a small recoil | no | the turn ends |
| `cheer` | joy with a small jump | no | tests pass, a push, a merge |
| `oops` | shakes it off | no | something failed |
| `sleep` | asleep | yes | four quiet minutes |

### 5.2 Hero: optional

`care`, `greet`, `ready`, `search`, `read`, `worry`, `watch`, `glad`, `proud`, `celebrate`, `fidget`, `drink`, `sprint`, `fetch`. A clip can name its `pose` (`sit`, `crouch` or `lie`; standing is left out). `enter_sit`, `leave_sit`, `enter_crouch`, `enter_lie` and `leave_lie` lead into a pose and out of it. A character may name poses of its own: the otter has `float` and `up`.

`care` is the value moment of section 2.4. It plays when the last helper is back. The helper is drawn inside the clip, so the clip can have its own `frame` and `anchor`. `guest: [from, to]` says where the helper is, counted from the hero, on the first and on the last frame. The helper walks to that place, faces the hero, and the two become one picture. At the end it looks away from the hero and leaves through the door.

A missing clip falls back, and the fallback always ends at a required one. `clipName` in `plugin/hooks/pack.ts` has the list. A missing way into or out of a pose is left out.

### 5.3 The ways between the clips

Nothing may jump. Between two clips there is always a way:

- `into_X` leads from the pose at rest to the first frame of `X`. A loop plays it backwards to come out again.
- `out_X` leads from the last frame of a clip that plays once, back to rest. `into_sprint` and `out_sprint` are the start and the stop, and `out_fetch` is what he does with the thing he brought.
- `outs` on a loop lists the frames where it can be left. The engine lets a loop run on to the next one.
- A clip that plays once is never cut, and a step on the way is always finished. What is carried comes home first, a little faster.
- He turns on his feet. From sitting or floating he gets up for a turn, and settles again after it.

`acts.py` draws these ways itself: each drawing remembers the pose it was made from, and `joins.py` fills the gap. `MANNER` in `joins.py` says how each character moves on the way. Miso's eyes go first and his tail last, Mochi's body goes before his head, Biscuit bounces. What cannot be joined is printed.

### 5.4 No borrowed moves

No clip is used for two characters. Before a new clip is drawn, look at what the others do in the same moment, and find what only this one would do. All seven say hello: Moss jumps, Biscuit gets a ball out of his bag, Miso stretches, Mochi gives a paw, Nori tips his hat, Yuzu dives and comes up with a puff, Mango flies a round and bows. Only small moves with one purpose, such as going down into a crouch, may look related.

### 5.5 The others

| Who | Required |
| - | - |
| helper | `go`, `work`; also `turn`, `stay` and `depart` |
| item | `go`, `stay`, `home` (lands with a bounce, then still; `rise` is how high it lies there); also `leap`, over the edge |

## 6. The files

`collie.char` and `farm.scene`. Both have the same build: a short header, a text part and the pictures.

```
bytes 0 to 3    "MOFU"
byte  4         kind: 1 character, 2 scene
byte  5         format version: 1
bytes 6 to 7    zero
bytes 8 to 11   length of the text part, big-endian
then            the text part: JSON, UTF-8
then            the pictures: PNG strips, one after another
last 4 bytes    CRC-32 of everything before, big-endian
```

- A picture is a PNG strip with a colour table and at most 64 colours. Colour 0 is empty.
- Each strip is stored once, in daylight. For morning, golden hour, night and dark themes the text part has a list of changes, from a day colour to its new colour. The engine changes the colour table inside the PNG before it draws, so the pictures stay as they are. Tested on Moss, the pup and the sheep: all 17 night strips came back pixel for pixel.
- One day colour has one new colour in each light. If a drawing needs two, the packer moves one of them by a single step of blue.
- PNG is compressed already, so the file is not packed a second time. The plugin needs no unpacking code.
- There is no code in a file, no links and no fonts. A file can only be looked at.
- Limit: 256 KB for each file. A drawing in the chat may have 131,072 characters, so a picture that is used more than once is written once in it.

Measured: the characters are 117 to 199 KB with all their clips and helpers, and the scenes are about 21 KB. The heaviest drawing has 88,000 characters. The generated file they replace was 244 KB.

### 6.1 Text part of a character

```json
{
  "id": "collie", "name": "Moss", "about": "I rest when the last sheep is in.", "by": "GYSA", "licence": "MIT",
  "moves": "walks", "scene": "farm",
  "words": { "pass": "That'll do.", "merged": "Good dog.", "compact": "A short water break", "helper": ["pup", "pups"] },
  "colours": { "night": { "#231c22": "#201f39" }, "dark": { "#241c22": "#7a7088" } },
  "hero": { "frame": [80, 64], "anchor": [40, 61], "clips": {
    "go":   { "at": 2375, "size": 1812, "frames": 8, "fps": 12, "loop": true, "speed": 2.25 },
    "wait": { "at": 9100, "size": 2100, "frames": 20, "fps": 12, "loop": true, "pose": "sit" } } },
  "helper": { "frame": [56, 44], "anchor": [28, 41], "clips": {} },
  "pics": { "hole": { "at": 60522, "size": 148, "w": 16, "h": 6, "ax": 8, "ay": 4 } },
  "faces": {}
}
```

- `scene` is where the character lives: one of the seven, or a file of the same name beside it.
- `with` on a clip adds small pictures that belong to it, like the hole Moss digs.
- `faces` are small heads, at most 40 x 36. The terminal shows them, because it cannot show the drawing, and so does the row of faces to pick from: `portrait` or `neutral` for everyone, `smile` or `happy` for the chosen one. They are optional.
- `about` is one line that the character says when someone picks it. It is optional.

### 6.2 Text part of a scene

The same head, then:

- `line`: `ground` or `water`.
- `layers`: five names of pictures, from far to near.
- `item`: an actor, like the hero. It can have `looks`: lists of colour changes, so that parcels come in four papers from one set of pictures.
- `words.item`: one and many, `["sheep", "sheep"]`.
- `decor`: everything else that stands or hangs in the land, the home and the door too. Each has a picture, where it is (`sky`, `ridge`, `ground`, `home` or `front`; `home` is the near side of the home, which covers the items in it, and the hero always stands before it), and optionally the times of day and the shots it belongs to. `every` repeats it over the land outside the stage, and `rise` lets it drift up, like smoke.
- `fixed` on a picture keeps its colours at every hour, like the moon.

## 7. Day one: seven pairs

| Character | One sentence | Moves | Worn thing | Gesture | Scene | Item to home | Helper |
| - | - | - | - | - | - | - | - |
| Collie, Moss | the professional | walks | red scarf | tilts his head | farm | sheep to the pen | pup |
| Golden retriever, Biscuit | never comes with empty paws | walks | blue bag with a ball in it | offers you the ball | autumn park | tennis balls to a basket | golden puppy |
| Samoyed, Mochi | snow-white, warm, always smiling | walks | a small lantern on a green strap | catches a snowflake on his tongue | snowy village | parcels to a sled | samoyed puppy |
| Orange cat, Miso | pretends not to care | walks | bell on a teal collar | licks a paw, looks at you | rooftops | balls of wool to a basket | kitten |
| Otter, Nori | never lets go | swims | a yellow fishing hat | turns his shell and looks at you | river cove | clams to a flat rock | otter pup |
| Dolphin, Yuzu | the athlete who leaves nobody behind | swims | an orange and white lifebuoy | stands on her tail and looks at you | open sea, lighthouse | bottles with letters to a boat | calf |
| Bird, Mango | small, loud and not afraid | flies | flying goggles on her brow | turns her head too far | jungle canopy | fruit to a nest | chick |

All names are settled.

## 8. How a character is made

1. One sentence, and three reference facts about the real animal: how it moves, rests and shows joy.
2. The key picture: `idle`, first frame, in the scene, at real size. Gate A.
3. The silhouette, the colour tables, and the head in four moods.
4. `go`, `wait` and `cheer`. These three show if the character is alive. Gate B.
5. The other clips and the helper.
6. The checker, then a full demo turn in its own scene and in one scene of the other kind. Gate C.

Gates are looked at by a person. Everything between is not.

### 8.1 What the checker refuses

- wrong frame size, anchor, colour count or file size, and missing required clips
- a pixel that is half transparent, and single loose pixels above 0.5% of the picture
- a loop whose last step is larger than its largest step inside
- a way between two clips with a step that is too wide
- feet that slide: the lowest pixels must move at the clip's speed
- a hero outside the height range, or one whose height at rest changes between clips by more than 2 pixels
- a hero that does not stand out from its scene at each time of day
- a drawing too heavy for the chat

It also makes one sheet with all clips at real size and at 4x, for the person at the gate.

## 9. The engine

Built, apart from the parts marked open:

1. `director.ts` speaks only the words of sections 1 and 5.
2. `pack.ts` reads the two files. It refuses a file with a wrong header, length or checksum, or without a required clip.
3. Moss and the farm become `collie.char` and `farm.scene`. In 56 still pictures, old against new, the day pictures are the same pixel for pixel. The night ones differ because every clip now has night colours.
4. The plugin contains the seven pairs of day one. Files from other people go to `~/.claude/mofu/characters/`.
5. `/mofu <id>` changes the character: `/mofu golden`, `/mofu cat`, `/mofu samoyed`, `/mofu otter`, `/mofu dolphin`, `/mofu bird`, `/mofu collie`. A first run shows a row of portraits to pick from, and `/mofu choose` opens it again. A name works too: `/mofu nori`.

## 10. Not in this version

A gallery, making a character from photos, sounds, more than one hero, and scenes with more than one line.
