# Mofu

The side bar of Mofu: a small planet with seven lands. Turn it with the mouse, and click a land to pick who lives above your Claude Code prompt. Everybody you drew with `/mofu draw` has a moon that goes round it. You can hide and show them here too. The change is there at once, in every open session.

You also need the `mofu` plugin for Claude Code, which draws the animals:

```bash
claude plugin install mofu --marketplace freyam/mofu
```

While Claude works, the helper of your animal is beside the working word in the chat, and does what Claude does in this very second. Claude Code gives that line too little room and puts a box with a label around it. If you say yes to the question on the first start, the side bar adds a few style rules to the panel of the Claude Code extension on your computer, and asks you to reload the window. After an update of Claude Code it does so again.

To undo it, turn off the setting `mofu.smallAnimal`. The rules are taken out, and the chat shows the normal line of Claude Code. The same happens when you uninstall the side bar.

Nothing is sent anywhere. Your choices are in one small file, `~/.claude/mofu/settings.json`.
