<p align="center"><img src="../assets/title.webp" width="720" alt="Mofu. Never wait alone. A small planet turns, and seven pixel-art animals live on it"></p>

# Mofu

When you work with Claude Code, you wait. So does the cursor. Mofu gives you both some company.

Type this in the Claude Code chat:

```
/plugin install mofu --marketplace freyam/mofu
```

Start a new session, and a small planet asks who moves in. That is all. It is free, it needs no account, and it runs on your computer.

The planet and the worlds are in VS Code. In a terminal you get a small face, with a look for each moment.

Seven animals live in small pixel worlds above your prompt. You pick one, and it acts out what Claude is doing: it searches when Claude searches, gets to work when Claude edits files, and comes closer when your tests fail. When the turn is done it tells you how it went, and then it rests until you need it again.

## Who keeps you company?

<table>
  <tr>
    <td width="50%"><img src="../assets/collie.gif" width="400" alt="A border collie jumps on a farm"><br><b>Moss</b>, for the one who herds six agents at once. Lives on a farm and brings the sheep home.<br><code>/mofu collie</code></td>
    <td width="50%"><img src="../assets/golden.gif" width="400" alt="A golden retriever takes a tennis ball out of a blue bag"><br><b>Biscuit</b>, for the one who loves to hear "You're absolutely right!" Lives in an autumn park and never comes with empty paws.<br><code>/mofu golden</code></td>
  </tr>
  <tr>
    <td><img src="../assets/cat.gif" width="400" alt="An orange cat stretches on a roof"><br><b>Miso</b>, for the one who skips all permissions. Lives on the rooftops and is only here because it's warm.<br><code>/mofu cat</code></td>
    <td><img src="../assets/samoyed.gif" width="400" alt="A white samoyed gives a paw in the snow"><br><b>Mochi</b>, for the one who says please to Claude. Lives in a snowy village and carries a lantern.<br><code>/mofu samoyed</code></td>
  </tr>
  <tr>
    <td><img src="../assets/dolphin.gif" width="400" alt="A dolphin with a lifebuoy comes up out of the sea"><br><b>Yuzu</b>, for the one who reads +12,482 lines and says LGTM. Lives in the open sea and leaves nobody behind.<br><code>/mofu dolphin</code></td>
    <td><img src="../assets/bird.gif" width="400" alt="A pink parrot with flying goggles lands in the jungle"><br><b>Mango</b>, for the one who has been called a stochastic parrot. Lives in the jungle and sings first, even when it's dark.<br><code>/mofu bird</code></td>
  </tr>
  <tr>
    <td><img src="../assets/otter.gif" width="400" alt="An otter in a yellow hat tips it"><br><b>Nori</b>, for the one with 3% context left, and it's fine. Lives in a river cove and never lets go of his shell. Almost never.<br><code>/mofu otter</code></td>
    <td><img src="../assets/yours.gif" width="400" alt="An empty place with a blinking cursor"><br><b>The eighth place is yours.</b> Say who you want, and Claude draws them for you.<br><code>/mofu draw a red fox with a green scarf</code></td>
  </tr>
</table>

The first time, a small planet asks you to pick. All seven live on it, and it turns to the one you choose. `/mofu choose` opens it again, and names work too: `/mofu nori`.

### Somebody of your own

<p align="center"><img src="../assets/drawn.gif" width="720" alt="A hedgehog under a leaf, a red fox in a bluebell wood and a superhero on the rings of a planet, all drawn by Claude"></p>

Claude drew these three. An animal, a robot, a ghost or a small superhero: say it in one sentence.

Type `/mofu draw` and your sentence, like `/mofu draw a red fox with a green scarf`. Claude draws one picture first and puts it above your prompt. You say yes, or what to change. Then it draws a world that nobody else has, with a home, a door and something to collect. You say yes again, and it draws all the moves and a small helper, checks them, and your character gets a moon of its own beside our planet, in `/mofu choose` and in the side bar. `/mofu draw` with the name changes it again.

It is a long task, and it uses your Claude limit like any other. It needs [uv](https://docs.astral.sh/uv/), which Claude asks about if you do not have it. If you would rather draw by hand, or want to give your character to a friend, read [draw your own](../docs/draw-your-own.md).

## What they do all day

<p align="center"><img src="../assets/work.gif" width="720" alt="An otter dives while Claude searches, a collie digs while Claude edits, a cat washes while Claude waits for you, a samoyed worries about two failed tests, a dolphin leaps over a rainbow when the tests pass, and a parrot sleeps"></p>

Each one has its own way to do it. When Claude edits files, Moss digs, Mochi ties up a parcel and Nori cracks a clam.

| When Claude... | they... |
| - | - |
| gets your prompt | get ready |
| thinks | watch closely, and ponder and pace when it takes longer |
| reads and searches | look for it too |
| edits files | get to work |
| looks at git, checks the types | have a look at the files too |
| builds and installs | bring what is needed |
| runs the tests | wait beside the files, and cannot keep still |
| goes to the web | run off and come back with something |
| needs you | come closer, do the one thing only they do, and call you now and then |
| hits an error | shake it off |
| fails a test | come closer |
| passes the tests, pushes or merges | celebrate |
| finishes | bark, meow, squeak, click or sing |

Most of what Claude does is a command in the shell. They know the tests from a build, and a build from a look at git.

They walk, swim or fly from place to place, and they finish what they are doing before they start something new. They are never frozen. While Claude thinks they watch, and while you read they sit with you, stretch, have a sip or look after what they collected, each in their own way. After four quiet minutes they fall asleep, and go on breathing.

### The work has a shape

Every file that Claude changes is a thing in their world: a sheep on the farm, a tennis ball in the park, a clam in the cove. When the tests pass or the turn ends, it goes home, into the pen, the basket or onto the rock.

When Claude sends out a subagent, a small one comes to help: a puppy, a kitten, a calf. When it is done, there is a moment between the two of them. Those are worth waiting for.

When tests fail, something gets away.

### Your time of day

The light follows your clock, from soft mornings to stars at night. The world is as wide as your chat, and everything gets smaller or bigger when your window does.

There is nothing to set up. There are no words either, because Claude Code already says what it does. `/mofu` hides them, and calls them back. In the terminal you get a face, with a look for each moment.

## Install

You need [Claude Code](https://claude.com/claude-code) 2.1.355 or later. The line at the top works in the chat, in VS Code and in a terminal. Restart Claude if it asks you to. Outside of a session, this does the same:

```bash
claude plugin install mofu --marketplace freyam/mofu
```

To say goodbye: `claude plugin uninstall mofu@mofu`.

### A side bar for VS Code, if you like

The planet is here too, and you can turn it with the mouse. Click a land or a moon to pick who lives there, and hide or show them. Download [mofu.vsix](https://github.com/freyam/mofu/releases/latest/download/mofu.vsix), and run "Extensions: Install from VSIX" in VS Code.

With the side bar, the helper of your animal is beside the working word while Claude is busy: the kitten, the puppy or the calf. It does what Claude does in this very second. It thinks, it answers, it works, or it runs for a tool. Claude Code has no room for it there, so the side bar adds a few style rules to the Claude Code extension on your computer. It asks you first, and the setting `mofu.smallAnimal` takes them out again.

## Privacy

Mofu works on your machine, and it sends nothing anywhere. It needs no key and no account. Only `/mofu draw` is a task for Claude, like any other: your wish goes to Claude, and uv downloads a few Python packages for the drawing tool.

## Make it yours

- [Draw your own](../docs/draw-your-own.md) character, with Claude or by hand. If you like how it turned out, open a pull request.
- [The character system](../docs/characters.md) is the full design: the clips, the scenes and the file format.
- [Development notes](../docs/development.md) have the settings, the file map and what to do when something is missing.

## Credits

Mofu is a hobby project and is not affiliated with Anthropic. MIT licence.
