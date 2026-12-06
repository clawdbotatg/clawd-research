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
key = os.environ.get("BANKR_API_KEY") or os.environ["BANKR_API"]
base = os.environ["BANKR_BASE_URL"]
model = os.environ.get("IMG_MODEL", "gpt-image-2.6-sunburst")
for name in (sys.argv[1:] or ART):
    bg, subj = ART[name]
    body = json.dumps({"model": model, "prompt": STYLE.format(bg=bg) + subj, "size": "1024x1024", "n": 1}).encode()
    req = urllib.request.Request(base + "/images/generations", body, {"Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "curl/8"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        print(name, "HTTP", e.code, e.read()[:400]); continue
    it = d["data"][0]
    raw = base64.b64decode(it["b64_json"]) if it.get("b64_json") else urllib.request.urlopen(it["url"]).read()
    open(f"art/{name}.png", "wb").write(raw); print(name, len(raw))
