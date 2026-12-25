"""The locked master palette: Golden meadow + collar red (approved 2026-12-04)."""

GOLDEN = {
    "coat black": ["#231c22", "#2e2630", "#3b3340", "#5a5060"],
    "coat cream": ["#b89f86", "#e4d2bd", "#fbf1e2", "#fffaf2"],
    "tongue": ["#c94f7c", "#ff6da8", "#ffb3cf"],
    "eye, nose": ["#1a1418", "#241c20", "#ffffff"],
    "field": ["#3e6b3a", "#5c8f45", "#8bb85a", "#c4dd84"],
    "sky": ["#8fc3e6", "#b9dcf0", "#ffe0b8", "#fff4dc"],
    "wool": ["#c9bfb4", "#ece6dd", "#fffdf8"],
    "wood": ["#6b4630", "#96673f", "#c0905a"],
}
RED = ["#9e2f2b", "#d9473b", "#ff8c6e"]
RIM = "#7a7088"          # dark-theme rim light on edges that face the light
WATER = ["#5a8fc0", "#8fc3e6", "#b9dcf0"]  # drops and the bowl: an outline under the sky ramp
OUTLINE = "#231c22"
# added by the world build (props and backgrounds): outlines, haze, sun, windows, cloud shade
WORLD_EXTRA = {
    "wood outline": ["#4a3026"], "roof outline": ["#6e2228"], "grass outline": ["#2f5233"],
    "far haze": ["#7fa9a0", "#97c0b0", "#b0d6c0"], "sun": ["#d98f2e", "#ffc94d", "#ffe89a"],
    "water outline (world)": ["#5e94c4"], "window glass": ["#55698a", "#a8bfd6"], "cloud shade": ["#9fc0da", "#d4e5ef"],
}


def rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def all_colours():
    out = []
    for ramp in GOLDEN.values():
        out += ramp
    out += RED + [RIM] + WATER
    for ramp in WORLD_EXTRA.values():
        out += ramp
    seen = []
    for c in out:
        if c not in seen:
            seen.append(c)
    return seen
