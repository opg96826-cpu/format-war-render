import urllib.request, urllib.parse, json, re, time, io, os
from PIL import Image

OUT_DIR = "/home/antigravity/documentary-studio/films/12_format_war/img"
CREDITS_PATH = "/home/antigravity/documentary-studio/films/12_format_war/credits.json"
os.makedirs(OUT_DIR, exist_ok=True)

WANT = {
    "betamax_three": "Three betamax vcrs.jpg",
    "betamax_hf150_front": "Sony Betamax SL-HF150 1.jpg",
    "betamax_hf150_back": "Sony Betamax SL-HF150 2.jpg",
    "betamax_sl_c7e": "Sony Betamax SL-C7E.jpg",
    "betamax_cassette": "Betamax Cassette.JPG",
    "betamax_blank": "Betamax-blank-front.jpg",
    "betamax_trinitron": "Sony Trinitron TV and Betamax VCR combo (2843497697).jpg",
    "betamax_recorder": "Sony-Betamax-Recorder.jpg",
    "betamax_portable": "SONY BETAMAX PORTABLE.jpg",
    "jvc_vhs_cassette": "JVC-VHS Cassette001.JPG",
    "jvc_early_vcr": "Early JVC VHS videorecorder (3803238887).jpg",
    "jvc_hr_s5960e": "JVC HR-S5960E VHS-recorder (crop).jpg",
    "jvc_hr_a592u": "JVC HR-A592U VCR.jpg",
    "sharp_vhs_vcr": "Sharp VC-H982 VHS VCR.jpg",
    "sony_hq": "Sony headquarters (crop).jpg",
    "jvc_t120_back": "JVC SX Gold T-120 VHS Tape (Back).jpg",
}

def clean(s): return re.sub(r"<[^>]+>", "", s or "").strip()[:80]
UA = {"User-Agent": "vintage-documentary-skill/1.0 (educational history video)"}

titles_list = list(WANT.values())
by_norm = {("File:" + v).replace("_", " "): k for k, v in WANT.items()}
meta_map = {}

for i in range(0, len(titles_list), 16):
    batch = titles_list[i:i+16]
    q = {
        "action": "query", "format": "json",
        "titles": "|".join("File:" + t for t in batch),
        "prop": "imageinfo", "iiprop": "url|size|extmetadata",
        "iiurlwidth": "1920", "redirects": "1"
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q)
    for attempt in range(5):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
            data = json.loads(raw)
            break
        except Exception as e:
            print(f"Batch {i} attempt {attempt+1} err: {e}", flush=True)
            time.sleep(8 * (attempt + 1))
    else:
        continue
    norm_map = {x["to"]: x["from"] for x in data.get("query", {}).get("normalized", [])}
    redir_map = {x["to"]: x["from"] for x in data.get("query", {}).get("redirects", [])}
    for p in data.get("query", {}).get("pages", {}).values():
        t = p.get("title", "")
        orig = t
        for _ in range(4):
            orig = redir_map.get(orig, norm_map.get(orig, orig))
        key = by_norm.get(orig.replace("_", " ")) or by_norm.get(t.replace("_", " "))
        if key and "imageinfo" in p:
            meta_map[key] = (t[5:], p["imageinfo"][0])
    time.sleep(2.0)

print(f"Resolved metadata for {len(meta_map)} / {len(WANT)} files", flush=True)
credits = {}

for key, (title, ii) in meta_map.items():
    dest = os.path.join(OUT_DIR, f"{key}.jpg")
    dl_url = ii.get("thumburl") or ii.get("url")
    for attempt in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(dl_url, headers=UA), timeout=45).read()
            im = Image.open(io.BytesIO(b)).convert("RGB")
            if im.width > 1920:
                im = im.resize((1920, int(im.height * 1920 / im.width)), Image.LANCZOS)
            im.save(dest, quality=91)
            md = ii.get("extmetadata", {})
            credits[key] = {
                "file": title,
                "licence": clean(md.get("LicenseShortName", {}).get("value", "")),
                "author": clean(md.get("Artist", {}).get("value", "")),
                "source": ii.get("descriptionurl", ""),
                "size": list(im.size),
            }
            print(f"OK   {key:24s} {im.size[0]:4d}x{im.size[1]:<4d}  {credits[key]['licence']}", flush=True)
            break
        except Exception as e:
            if "429" in str(e):
                time.sleep(8 * (attempt + 1))
            else:
                print(f"FAIL {key}: {e}", flush=True)
                break
    time.sleep(0.55)

json.dump(credits, open(CREDITS_PATH, "w"), indent=1, ensure_ascii=False)
print(f"\nTotal saved in credits.json: {len(credits)}", flush=True)
