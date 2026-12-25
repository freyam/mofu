"""The clock of the launch film. The pictures and the music both count from here. Every scene is as long as whole bars."""
BPM = 108
BEAT = 60 / BPM
BAR = 4 * BEAT
MOSS = 4 * BAR  # after the cursor was alone: one farm, flat
PLANET = MOSS + 2 * BAR  # it bends, and turns once
STOPS = (0, 3, 6, 8, 11, 14, 16)  # beats: Biscuit, Miso, Mochi, Yuzu, Mango, Nori, and he stays
SESSION = PLANET + 5 * BAR
ASK = SESSION + 10 * BAR
SPACE = ASK + 4 * BAR
LENGTH = SPACE + 8 * BAR
# /mofu draw: who, the wish, the light, the beat of the first letter, the beat of the return key, and the clip that is their hello
COMMAND = "/mofu draw "
WISHES = (("hedgehog", "a hedgehog", "morning", 2.0, 3, "greet"), ("red-fox", "a red fox", "day", 7.1, 8, "greet"), ("sherbet", "a superhero", "golden", 11.1, 12, "go"))
DRAWN_IN = 1.35  # beats from the return key until somebody is there
