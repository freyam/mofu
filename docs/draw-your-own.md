# Draw your own

Seven characters come with Mofu. The eighth place is yours. There are two ways: Claude draws for you, or you draw by hand.

## With Claude

Type this in Claude Code, with your own words after `draw`:

```
/mofu draw a red fox with a green scarf
```

It does not have to be an animal. A robot, a ghost or a small superhero works too. Claude draws nobody from a film, a game or a book, and no real person.

1. Claude thinks of who this is, and draws one picture. It stands above your prompt, in a borrowed world for now.
2. You say yes, or what to change. Nothing else is drawn before you say yes.
3. Claude draws a world of its own: the land in four lights, a home, a door, and what they collect when Claude changes a file. You say yes again.
4. Claude draws the walk, the wait and the joy, then all the other moves and the small helper. A checker looks for jumps, sliding feet, cut ears and weak colours.
5. Your character is in `/mofu choose` and in the side bar, on a moon of their own. It has the ground and the colours of the world that Claude drew.

To change it later, say its name: `/mofu draw make the tail of Fern bigger`. To give it to a friend, send `<name>.char` and `<name>.scene` from `~/.claude/mofu/characters/`. They put them into the same folder on their computer. Without the second file, your character lives in one of our worlds there. To take one away, delete its files there, or ask Claude.

This is a long task and uses your Claude limit. A stronger model draws better. The tool is written in Python and runs with [uv](https://docs.astral.sh/uv/); Claude asks you before it installs it. The drawings are in `~/.claude/mofu/drawings/`, and the rules that Claude follows are in [GUIDE.md](../plugin/draw/GUIDE.md).

## By hand

You need a drawing tool for pixel art (Aseprite, Piskel, LibreSprite, anything that saves PNG), [uv](https://docs.astral.sh/uv/), and one picture to begin with.

### Your first picture

```bash
git clone https://github.com/freyam/mofu
cd mofu/art
uv run draw.py new fox
```

This makes a folder, `characters/fox`, with three files:

- `hero.idle.png` is a grey lump with two eyes. Draw over it.
- `guide.png` shows where things go: feet on the brown edge, the top of the head in the green band, the middle on the red line. The blue line is the water, for somebody who swims.
- `character.json` has the name, the words and the world.

Draw your fox, looking to the right. Then:

```bash
uv run draw.py build fox
```

Start a new Claude Code session and type `/mofu fox`. There it is, above your prompt. It does not move yet, and a small copy of it plays the helper. The tool also makes `preview.gif`, so you can look at it without Claude Code, and it prints what is still to draw.

Draw one more clip, build again, start a new session. That is all there is to it.

### A picture that moves

A clip is one PNG with the frames side by side. Each frame is 80 wide and 64 high, so a clip of 8 frames is 640 x 64. It plays 12 frames a second. The file name says what it is: `hero.go.png`, `hero.sleep.png`.

| Clip | What it shows | When it plays |
| - | - | - |
| `idle` | breathes, and is content | nothing happens |
| `go` | walks, swims or flies to the right | on the way to somewhere |
| `turn` | turns from right to left | before it goes back |
| `look` | looks closely | Claude thinks, reads or searches |
| `work` | is busy | Claude edits files |
| `wait` | the gesture that only this animal has | Claude needs you |
| `call` | makes one sound | the turn is done |
| `cheer` | is happy | the tests pass |
| `oops` | shakes it off | something failed |
| `sleep` | sleeps | four quiet minutes |

`turn`, `call`, `cheer` and `oops` play once. Begin and end them in the pose of `idle`. The others go round and round, so the last frame has to lead back to the first.

The helper is a small one that comes when Claude sends a subagent. Its frames are 56 x 44, with the feet in row 41. It has two clips: `helper.go.png` and `helper.work.png`.

There are more clips if you want them, like `greet`, `search`, `read` and `celebrate`. [characters.md](characters.md) has the list.

### The words

```json
{
  "name": "Fern",
  "about": "I was never here.",
  "by": "Your name",
  "licence": "MIT",
  "moves": "walks",
  "scene": "park",
  "words": {
    "pass": "Clean getaway.",
    "merged": "Nobody saw a thing.",
    "compact": "A short nap",
    "helper": ["kit", "kits"]
  },
  "clips": { "go": { "speed": 2.25 } }
}
```

- `about` is what they say when somebody picks them. `pass` belongs to passing tests, and `merged` to a merge. The demo says `pass`, and a screen reader reads both with the picture.
- `moves` is `walks`, `swims` or `flies`.
- `scene` is where they live: `farm`, `park`, `roofs`, `village` or `jungle`. If they swim, `cove` or `sea`.
- `speed` is how many pixels `go` travels in one frame. If the feet slide, change it until they stay where they are put down.
- In `clips` you can also set `fps`, for example `"sleep": { "fps": 8 }`.

If you like, add `face.neutral.png` and `face.happy.png`, at most 40 x 36. They show in the terminal and in the row of faces.

## What makes a good one

- One idea. Miso says he does not care. Nori never lets go of his shell. If you can say it in one sentence, you can draw it.
- One thing they wear or carry that nobody else has.
- A `wait` that only this animal could do. It is the clip people see most.
- Hard edges and few colours. A pixel is there or not, and 16 colours are plenty. You draw by day only; the tool makes the morning, the evening and the night.
- Your own drawing. Please do not send characters from films or games, or pictures that belong to somebody else.

## Share it

A character is one file, `characters/fox/fox.char`. Give it to a friend, and they put it in `~/.claude/mofu/characters/`. It holds text and pictures and no code.

To show it to everybody, open a pull request with your folder. The pictures and `character.json` are enough.
