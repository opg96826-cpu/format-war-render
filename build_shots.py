"""Build shots.json for 'The Format War: VHS vs. Betamax' (Full 15:02 4K).
Enforces:
- 0.00 to 902.50s timeline (voiceover ends at 898.12s, endcard holds to 902.5s)
- All 28 crisp unique archival images used (0 unused, 0 hero repeats)
- Strictly landscape images (w >= h) for living and year shots
- Zero consecutive same shot type (except desk -> living)
- Valid POSTCARD_LAYOUTS: hero_left, wide_portrait, hero_center
- Plain ASCII only in Quicksand postcard text
"""
import json, os
from PIL import Image

PROJ = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(PROJ, "img")
DURATION = 902.5

def dim(name):
    with Image.open(os.path.join(IMG_DIR, f"{name}.jpg")) as im:
        return im.size

def desk(start, prints, target, year_text, year_at, sub):
    return {
        "type": "desk",
        "start": start,
        "prints": prints,
        "target": target,
        "year": {"text": year_text, "at": year_at},
        "sub": sub,
    }

def living(start, image, label, label_at=None, tin="cut", zoom=1.08, pan=28, dark=0.08):
    return {
        "type": "living",
        "start": start,
        "in": tin,
        "image": image,
        "label": label,
        "label_at": label_at if label_at is not None else round(start + 0.45, 2),
        "zoom": zoom,
        "pan": pan,
        "dark": dark,
    }

def postcard(start, layout, photos, lines, tin="blurwash", foot=None):
    return {
        "type": "postcard",
        "start": start,
        "in": tin,
        "layout": layout,
        "photos": [{"img": p[0], "label": p[1]} for p in photos],
        "lines": [{"text": ln[0], "at": ln[1]} for ln in lines],
        **({"foot": foot} if foot else {}),
    }

def year_shot(start, image, year_text, year_at, side, info, tin="cut", foot=None):
    return {
        "type": "year",
        "start": start,
        "in": tin,
        "image": image,
        "year": {"text": year_text, "at": year_at, "side": side, "info": info},
        **({"foot": foot} if foot else {}),
    }

def plates(start, imgs, card_head, card_lines, tin="bfly", card_at=None):
    return {
        "type": "plates",
        "start": start,
        "in": tin,
        "plates": [{"img": im, "ring_at": round(start + 0.9 + idx * 0.6, 2)} for idx, im in enumerate(imgs)],
        "card": {
            "head": card_head,
            "at": card_at if card_at is not None else round(start + 0.4, 2),
            "lines": card_lines,
        },
    }

def title(start, main, sub, tin="bfly", at=None, sub_at=None):
    return {
        "type": "title",
        "start": start,
        "in": tin,
        "title": main,
        "sub": sub,
        "at": at if at is not None else round(start + 0.15, 2),
        "sub_at": sub_at if sub_at is not None else round(start + 1.25, 2),
    }

def endcard(start, main, sub):
    return {
        "type": "endcard",
        "start": start,
        "in": "tvoff",
        "title": main,
        "sub": sub,
    }

shots = [
    # --- COLD OPEN: TOKYO 1976 (0.00 - 93.88) ---
    desk(
        0.00,
        ["betamax_blank", "jvc_vhs_cassette", "jvc_early_vcr", "betamax_recorder", "blockbuster_interior", "betacam_300ap"],
        "betamax_sl_c7e",
        "1976", 1.1,
        "Tokyo · Japan"
    ),
    living(
        6.80, "betamax_sl_c7e", "Sony Betamax — Tokyo, Autumn 1976",
        label_at=7.3, tin="cut", zoom=1.08, pan=24, dark=0.08
    ),
    postcard(
        26.00, "hero_left",
        [("akio_morita", "Akio Morita, Sony"), ("betamax_cassette", "Betamax L-750 tape")],
        [
            ("Sleek black cassette", 29.6),
            ("Sharper picture", 34.0),
            ("JVC brings VHS", 54.6),
        ],
        tin="blurwash", foot="Sony vs JVC - autumn 1976"
    ),
    title(
        89.00, "THE FORMAT WAR", "VHS  vs.  Betamax",
        tin="bfly", at=89.2, sub_at=91.4
    ),

    # --- ACT I: THE 1975 BETAMAX LAUNCH & 1-HOUR FLAW (100.00 - 200.00) ---
    year_shot(
        100.00, "betamax_recorder", "1975", 105.0, "right",
        "First home Betamax deck hits shelves", tin="cut",
        foot="Before the VCR, television vanished when it aired"
    ),
    postcard(
        135.00, "wide_portrait",
        [("betamax_trinitron", "Sony Trinitron console"), ("sony_hq", "Sony headquarters")],
        [
            ("Price: $2,295 console", 142.0),
            ("One fatal flaw:", 162.3),
            ("Max time: 60 minutes", 174.0),
        ],
        tin="blurwash", foot="Coat-pocket tape vs 2-hour movies"
    ),

    # --- ACT II: JVC'S MANIFESTO & ENGINEERING DUEL (200.00 - 346.00) ---
    living(
        198.00, "jvc_early_vcr", "JVC Yokohama Lab — The VHS Matrix",
        label_at=198.6, tin="cut", zoom=1.07, pan=22, dark=0.08
    ),
    postcard(
        220.00, "hero_center",
        [("jvc_vhs_cassette", "JVC VHS cassette"), ("betamax_three", "Stacked Beta decks")],
        [
            ("VHS Manifesto", 220.5),
            ("2+ hours recording", 229.0),
            ("Easy to license", 238.0),
        ],
        tin="blurwash", foot="Shizuo Takano & Yuma Shiraishi"
    ),
    title(
        248.50, "HR-3300", "The Engineering Duel",
        tin="bfly", at=248.7, sub_at=250.2
    ),
    living(
        260.00, "betamax_portable", "Helical-Scan Azimuth — U-Load vs. M-Load",
        label_at=260.6, tin="cut", zoom=1.06, pan=24, dark=0.08
    ),
    postcard(
        304.00, "hero_left",
        [("betamax_hf150_front", "Sony Beta Hi-Fi front"), ("betamax_hf150_back", "Sony Beta Hi-Fi back")],
        [
            ("U-load: continuous", 306.0),
            ("M-load: faster swap", 316.4),
            ("Simpler to build", 328.0),
        ],
        tin="blurwash", foot="Precision vs mass manufacturing"
    ),

    # --- ACT III: MATSUSHITA COUP & OPEN ALLIANCE (344.50 - 515.00) ---
    title(
        344.50, "MATSUSHITA", "The Factory Floor Verdict",
        tin="bfly", at=344.7, sub_at=346.2
    ),
    postcard(
        353.00, "wide_portrait",
        [("akio_morita_72", "Akio Morita in 1972"), ("betamax_blank", "Blank Betamax tape")],
        [
            ("Matsushita decision", 353.5),
            ("Sony lobbies hard", 360.5),
            ("Founder backs VHS", 399.6),
        ],
        tin="blurwash", foot="Panasonic muscle joins JVC"
    ),
    title(
        408.50, "THE ALLIANCE", "Open Blueprints vs. Locked Castle",
        tin="bfly", at=408.7, sub_at=410.2
    ),
    living(
        420.00, "jvc_hr_a592u", "Hitachi, Sharp, Mitsubishi & RCA Join VHS",
        label_at=420.6, tin="cut", zoom=1.07, pan=22, dark=0.08
    ),
    postcard(
        458.00, "hero_center",
        [("sharp_vhs_vcr", "Sharp VHS Hi-Fi deck"), ("jvc_hr_s5960e", "JVC Super VHS deck")],
        [
            ("RCA asks for 4 hours", 460.0),
            ("LP/EP modes born", 468.0),
            ("Retail army arrives", 487.0),
        ],
        tin="blurwash", foot="Every major store stocked VHS"
    ),

    # --- ACT IV: SUPREME COURT & HOLLYWOOD (515.00 - 608.00) ---
    year_shot(
        522.00, "supreme_court", "1984", 554.3, "left",
        "Sony wins 5-4 at the Supreme Court", tin="cut",
        foot="Home recording becomes legal forever"
    ),
    postcard(
        535.00, "hero_left",
        [("jack_valenti", "Jack Valenti, MPAA"), ("jvc_t120_back", "VHS T-120 tape back")],
        [
            ("Universal vs Sony", 535.5),
            ("Valenti fights VCR", 537.0),
            ("Network effect hits", 592.0),
        ],
        tin="blurwash", foot="More homes meant more VHS shelves"
    ),

    # --- ACT V: BLOCKBUSTER ERA & RENTAL GOLD RUSH (608.00 - 763.00) ---
    title(
        608.50, "FRIDAY NIGHT", "Blockbuster & The Rental Boom",
        tin="bfly", at=608.7, sub_at=610.5
    ),
    living(
        618.00, "blockbuster_interior", "Inside Blockbuster Video — The VHS Empire",
        label_at=618.6, tin="cut", zoom=1.08, pan=28, dark=0.08
    ),
    plates(
        660.00,
        ["blockbuster_anchorage", "blockbuster_closing", "blockbuster_closed"],
        "RENTAL ECONOMICS",
        [
            "$89 wholesale rental tapes",
            "$19.95 sell-through hits",
            "9,000+ Blockbuster stores",
            "1 survivor left: Bend, OR",
        ],
        tin="bfly", card_at=661.0
    ),

    # --- ACT VI: 1988 SURRENDER & BETACAM VICTORY (763.00 - 820.00) ---
    year_shot(
        763.00, "betacam_300ap", "1988", 764.1, "right",
        "Sony begins selling VHS recorders", tin="cut",
        foot="Final Betamax tapes halted March 2016"
    ),
    living(
        795.00, "betacam_d600p", "Sony Betacam — King of Broadcast TV News",
        label_at=795.6, tin="cut", zoom=1.08, pan=24, dark=0.08
    ),

    # --- ACT VII: BLU-RAY, DVD & THE ETERNAL LAW (820.00 - 902.50) ---
    plates(
        822.00,
        ["betacam_sx_01", "betacam_sx_side"],
        "NEXT FORMAT WARS",
        [
            "Blu-ray crushes HD DVD",
            "DVD & streaming sweep VHS",
            "USB-C vs Lightning",
            "Platforms beat solo labs",
        ],
        tin="bfly", card_at=823.0
    ),
    endcard(
        897.50,
        "THE FORMAT WAR",
        "VHS vs. Betamax  ·  A Documentary Essay"
    ),
]

# --- STRICT VALIDATION ---
all_imgs = sorted(f[:-4] for f in os.listdir(IMG_DIR) if f.endswith(".jpg"))
used_imgs = set()
hero_imgs = {}
prev_type = None
for i, s in enumerate(shots):
    t = s["type"]
    if prev_type is not None and t == prev_type and not (prev_type == "desk" and t == "living"):
        raise AssertionError(f"Consecutive same shot type at idx {i}: {t}")
    prev_type = t
    if t == "desk":
        used_imgs.update(s["prints"])
        used_imgs.add(s["target"])
    elif t in ("living", "year"):
        im = s["image"]
        w, h = dim(im)
        if w < h:
            raise AssertionError(f"Portrait image in {t} shot {i}: {im} ({w}x{h})")
        if im in hero_imgs:
            raise AssertionError(f"Hero repeat: {im} at {hero_imgs[im]} and {i}")
        hero_imgs[im] = i
        used_imgs.add(im)
    elif t == "postcard":
        if s["layout"] not in ("hero_left", "wide_portrait", "hero_center"):
            raise AssertionError(f"Invalid layout {s['layout']} at shot {i}")
        for p in s["photos"]:
            used_imgs.add(p["img"])
        for ln in s["lines"]:
            assert len(ln["text"]) <= 24, f"Postcard line too long ({len(ln['text'])}): {ln['text']}"
            assert ln["text"].isascii(), f"Non-ASCII postcard line: {ln['text']}"
        if "foot" in s:
            assert s["foot"].isascii(), f"Non-ASCII foot: {s['foot']}"
    elif t == "plates":
        for p in s["plates"]:
            used_imgs.add(p["img"])

# Check strictly increasing starts
for i in range(1, len(shots)):
    assert shots[i]["start"] > shots[i-1]["start"], f"Non-increasing start at {i}"

unused = set(all_imgs) - used_imgs
if unused:
    raise AssertionError(f"Unused images: {sorted(unused)}")

out = {"duration": DURATION, "audio": "voiceover.mp3", "shots": shots}
with open(os.path.join(PROJ, "shots.json"), "w") as f:
    json.dump(out, f, indent=2)

print(f"OK: All {len(used_imgs)}/{len(all_imgs)} images used!")
print(f"OK: Zero hero repeats!")
print(f"OK: Zero consecutive same shot types!")
print(f"Wrote shots.json ({len(shots)} shots, duration={DURATION}s = {DURATION/60:.2f} min)")
