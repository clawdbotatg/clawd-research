#!/usr/bin/env python3
"""Generate the meme-card art. Needs BANKR_API_KEY + BANKR_BASE_URL in the env.
usage: gen.py [name ...]   (no names = all)"""
import os, sys, json, base64, urllib.request
STYLE = ("Painterly digital illustration that looks like a soft, slightly smudged oil painting, the kind used in "
 "wholesome absurd internet memes. One small chubby animal character, centered, full body, with big glossy dark eyes "
 "and a calm, solemn, slightly smug expression. Behind it a glowing halo and soft radiating light rays on a muted "
 "pastel {bg} background. Reverent and funny at the same time. Rich detail in fur, cloth folds and lighting. "
 "Keep the top fifth and bottom fifth of the picture plain and empty for captions. "
 "No text, no letters, no words, no watermark, no border. Square image. Subject: ")
ART = {
 "mouse": ("misty grey-green", "a round field mouse dressed as a wizard, wearing a tall crooked patched sage-green pointed hat, "
   "holding a gnarled wooden staff taller than itself with a small stone tied on top with string, standing on a mossy rock and "
   "stepping forward bravely into thick fog."),
 "frog": ("lavender-blue", "a plump green frog wearing a draped blue toga like an ancient philosopher, one webbed finger raised "
   "high as if making a polite objection, the other hand open at its side, standing on a small stone pedestal."),
 "capybara": ("deep indigo starry", "a very calm capybara in a white astronaut suit with the helmet off, sitting cross-legged and "
   "meditating with eyes half closed, floating in space, a tiny orange balanced on its head, a few small red warning lights blinking far behind it."),
 "penguin": ("pale peach sunrise", "a small chubby penguin in a tiny yellow hard hat hauling a huge homemade red and white rocket up a "
   "snowy hill with a rope over its shoulder, leaning far forward with effort, one sweat drop, determined face."),
 "raccoon": ("warm cream-yellow", "a raccoon scientist in a tiny white lab coat with safety goggles pushed up on its forehead, fur "
   "singed and puffed out with soot, holding a cracked smoking glass beaker in one paw and happily writing notes on a clipboard with the other."),
}
PAINT = ("Painterly digital illustration that looks like a soft, slightly smudged oil painting with visible brush strokes, "
 "rich detail and warm glowing light. No text, no letters, no numbers, no words, no watermark, no border. ")
SCENES = {
 "hero": ("3072x2048", PAINT + "A wide deep-space scene. The left two thirds of the picture is calm, dark, nearly empty navy-indigo space "
   "with only faint small stars and very soft nebula haze, because text will be placed there. In the right quarter of the picture only, a charming retro toy-like "
   "rocket flies upward with its nose pointing up and slightly to the left, and its flame trailing down toward the bottom right corner, so the whole "
   "rocket and all of its flame stay inside the right third of the picture and nothing bright enters the left two thirds. The rocket takes up most of the picture height: bright red pointed nose cone, cream-white body "
   "with one extra-large round glass cockpit window with a brass riveted rim, as wide as the rocket body, and a thin red stripe, three teal fins, and a long bright yellow-orange flame with a soft halo of "
   "light and radiating rays glowing behind the rocket. Near the top, just left of the rocket, a small purple ringed planet with a golden ring. "
   "A small pale cratered moon near the top right corner. Inside the big cockpit window, clearly visible and drawn large, sits the pilot: a cute chubby leopard gecko with yellow skin covered in dark spots and big glossy dark eyes, wearing a worn leather flight jacket, a red scarf and goggles pushed up on its forehead, calm confident smile, both hands on the control stick, a couple of small red warning lights glowing on its dashboard. Important: the pilot is not upright. Its whole body and seat are tilted at exactly the same angle as the rocket, seated along the rocket's long axis with its head toward the nose cone, leaning forward and looking ahead in the direction the rocket is flying (up and to the left), so it clearly looks like it is flying the ship."),
 "mars": ("1024x1024", PAINT + "The planet Mars as a perfect sphere seen from space, rusty red-orange with darker craters and a pale polar cap, "
   "softly lit from the upper left. The planet fills the frame, touching all four edges. Plain black background in the corners."),
 "tex-yellow": ("1536x1024", PAINT + "An abstract background only: warm golden yellow oil paint on canvas, soft broad brush strokes, with a faint "
   "glow in the center and gentle radiating light rays. Even and calm, low contrast, no objects at all."),
 "tex-purple": ("1536x1024", PAINT + "An abstract background only: rich violet-purple oil paint on canvas, soft broad brush strokes, faint tiny stars and "
   "gentle radiating light rays from the center. Even and calm, low contrast, no objects at all."),
 "tex-cream": ("1536x1024", PAINT + "An abstract background only: warm cream and pale parchment oil paint on canvas, soft broad brush strokes, very subtle "
   "warm glow. Even and calm, very low contrast, no objects at all."),
 "tex-red": ("1536x1024", PAINT + "An abstract background only: warm orange-red oil paint on canvas, soft broad brush strokes, a faint sunrise glow. "
   "Even and calm, low contrast, no objects at all."),
}
ICON = ("Painterly digital illustration that looks like a soft, slightly smudged oil painting, the kind used in "
 "wholesome absurd internet memes. One small chubby animal character with big glossy dark eyes, drawn large so it fills most "
 "of the picture, with a soft glowing halo and light rays behind it. Rich detail and warm lighting. Bold simple shapes that "
 "still read when printed small. No text, no letters, no words, no watermark, no border. Square image. Subject: ")
SCENES.update({
 "coop": ("1024x1024", STYLE.format(bg="teal-green") + "a small green gecko lizard gamer sitting on a beanbag, wearing a big chunky gaming headset "
   "with a microphone, gripping a game controller with both hands, mouth open calling out to its teammates, excited and focused, lit by the blue glow of a screen."),
 "pilot": ("1024x1024", STYLE.format(bg="deep navy starry") + "a small bearded dragon lizard pilot in a worn leather flight jacket and goggles pushed up on its "
   "forehead, sitting in a tiny open spaceship cockpit, both hands steady on the control stick, perfectly calm with a small confident smile, while red "
   "warning lights flash on the dashboard and big rocks of an asteroid field drift close all around."),
 "calm": ("1536x1024", PAINT + "A wide picture split down the middle into two halves by a thin dark vertical line, showing the same small bearded "
   "dragon lizard pilot in the same tiny spaceship cockpit twice, with the same red warning lights flashing and the same asteroids outside in both halves. "
   "Left half: cold grey-blue light, the pilot is terrified, hunched and frozen, eyes huge, sweating, claws over its mouth, not touching the controls. "
   "Right half: warm golden light with a glowing halo behind its head, the same pilot is calm with a small confident smile, goggles pushed up, both hands "
   "steady on the control stick, a wrench tucked in its jacket pocket. In each half the pilot is centered and large. Keep the top fifth and bottom fifth of the picture darker and plain for captions."),
 "radio": ("1024x1024", ICON + "a green frog astronaut in a white space suit with a clear bubble helmet, standing on the dusty red surface of Mars, "
   "holding a chunky handheld radio with a long antenna up to its helmet and calling for help, a small broken rocket smoking behind it, dark starry sky."),
 "fuel": ("1024x1024", ICON + "a happy pink axolotl in a small astronaut suit with the helmet off, hugging a huge orange carrot and taking a big bite, "
   "an apple and a glass of water beside it, warm golden yellow background."),
 "work": ("1024x1024", ICON + "a determined little beaver in a welding mask pushed up on its forehead and a tool belt, tightening a bolt on a rocket fin "
   "with a big wrench late at night, sparks flying, one sweat drop, proud grin, warm orange-red background."),
})
STICK = ("A die-cut vinyl sticker with a thick clean white border around the outline, on a fully transparent background. Painterly digital "
 "illustration that looks like a soft, slightly smudged oil painting, rich detail, warm light. No text, no letters, no shadow outside the sticker, "
 "nothing outside the white border. No halo and no ring above the head. One chubby character with big glossy eyes, full body, large, filling the picture: ")
STICKERS = {
 "s-radio": "a green frog astronaut in a white space suit with a clear bubble helmet, holding a chunky handheld radio with a long antenna up to its helmet, mouth open calling for help, waving its other hand.",
 "s-tap": "a small proud green chameleon in blue plumber overalls standing next to a big shiny brass water tap, turning its handle with both hands, clear water pouring from the tap into a drinking glass that is filling up, confident grin.",
 "s-gecko": "a cute leopard gecko pilot with yellow skin covered in dark spots and big glossy dark eyes, wearing a worn leather flight jacket, a red scarf and goggles pushed up on its forehead, riding inside a small retro toy rocket with a red nose cone, cream body, teal fins and a short orange flame, leaning forward with both hands on the control stick, calm confident smile.",
 "s-fuel": "a happy pink axolotl in a small astronaut suit with the helmet off, hugging a huge orange carrot with green leaves and taking a big bite.",
 "s-work": "a determined little beaver with a welding mask pushed up on its forehead and a tool belt, gripping a big wrench in both paws mid-swing, one sweat drop, proud grin, a few sparks.",
 "s-coop": "a small green gecko lizard gamer wearing a big chunky gaming headset with a microphone, gripping a game controller with both hands, mouth open calling out to teammates, excited, leaning forward.",
 "s-pilot": "a small leopard gecko pilot with yellow skin covered in dark spots, a fat banded tail and big dark eyes, in a worn leather flight jacket, scarf and goggles pushed up on its forehead, sitting in a tiny open red and white spaceship, both hands steady on the control stick, calm confident smile, red warning lights on the dashboard, two small asteroids touching the ship.",
 "s-luck": "a small cheerful armadillo gardener with a banded armored shell, long snout and pointy ears, in a straw hat and muddy boots, kneeling in a little garden patch full of four-leaf clovers, watering them with a small tin watering can and holding up one big bright four-leaf clover proudly in the other hand, dirt on its knees.",
 "s-mouse": "a round field mouse dressed as a wizard, wearing a tall crooked patched sage-green pointed hat and cloak, holding a gnarled wooden staff taller than itself, stepping forward bravely off a mossy rock with wisps of fog around its feet, solemn face.",
 "s-frog": "a plump green frog wearing a draped blue toga like an ancient philosopher, one webbed finger raised high as if making a polite objection, the other hand open at its side, standing on a small stone pedestal, calm smug face.",
 "s-penguin": "a small chubby penguin in a tiny yellow hard hat hauling a big homemade red and white rocket on a sled with a rope over its shoulder, leaning far forward with effort, one sweat drop, determined face.",
 "s-raccoon": "a raccoon scientist in a tiny white lab coat with safety goggles pushed up on its forehead, fur singed and puffed out with soot, big happy grin, a pencil tucked behind one ear. It has exactly two arms: its left paw holds up a cracked smoking glass beaker and its right paw hugs a clipboard against its chest. No other arms or hands.",
}
for k, v in STICKERS.items(): SCENES[k] = ("1024x1024", STICK + v)
key = os.environ.get("BANKR_API_KEY") or os.environ["BANKR_API"]
base = os.environ["BANKR_BASE_URL"]
model = os.environ.get("IMG_MODEL", "gpt-image-2.6-sunburst")
for name in (sys.argv[1:] or list(ART) + list(SCENES)):
    if name in SCENES: size, prompt = SCENES[name]
    else: bg, subj = ART[name]; size, prompt = "1024x1024", STYLE.format(bg=bg) + subj
    opts = {"model": model, "prompt": prompt, "size": size, "n": 1}
    if name in STICKERS: opts.update(background="transparent", output_format="png")
    body = json.dumps(opts).encode()
    req = urllib.request.Request(base + "/images/generations", body, {"Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "curl/8"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        print(name, "HTTP", e.code, e.read()[:400]); continue
    it = d["data"][0]
    raw = base64.b64decode(it["b64_json"]) if it.get("b64_json") else urllib.request.urlopen(it["url"]).read()
    open(f"art/{name}.png", "wb").write(raw); print(name, len(raw))
