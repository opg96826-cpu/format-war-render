import urllib.request, urllib.parse, json, re, time, io, os
from PIL import Image

OUT_DIR = "/home/antigravity/documentary-studio/films/12_format_war/img"
CREDITS_PATH = "/home/antigravity/documentary-studio/films/12_format_war/credits.json"
credits = json.load(open(CREDITS_PATH)) if os.path.exists(CREDITS_PATH) else {}

EXTRA = {
    "blockbuster_interior": "Interior of last Blockbuster Video.jpg",
    "blockbuster_closed": "BlockBuster-Video-Store-Closed.jpg",
    "blockbuster_anchorage": "Anchorage Blockbuster video store (41894012562).jpg",
    "blockbuster_closing": "Blockbuster Video closing sale -02- (9719273896).jpg",
    "betacam_sx_01": "Sony Betacam SX 01.jpg",
    "betacam_sx_side": "Sony Betacam SX Side View.jpg",
    "betacam_d600p": "Sony BVW-D600P Betacam SP.jpg",
    "betacam_300ap": "Sony BVW-300AP 20040307.jpg",
    "betacam_vtr": "Sony BetacamSP BVW-75 Editing VTR.jpg",
    "supreme_court": "US Supreme Court.JPG",
    "akio_morita_72": "Akio Morita e Laudo Natel (1972).jpg",
    "akio_morita": "Morita Akio.jpg",
    "jack_valenti": "Jack Valenti and friends with the President.jpg",
}

def clean(s): return re.sub(r"<[^>]+>", "", s or "").strip()[:80]
UA = {"User-Agent": "vintage-documentary-skill/1.0 (educational history video)"}

q = {
    "action": "query", "format": "json",
    "titles": "|".join("File:" + t for t in EXTRA.values()),
    "prop": "imageinfo", "iiprop": "url|size|extmetadata",
    "iiurlwidth": "1920", "redirects": "1"
}
url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q)
for attempt in range(5):
    try:
        data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read())
        break
    except Exception as e:
        print(f"meta err {attempt+1}: {e}", flush=True)
        time.sleep(8 * (attempt + 1))
else:
    raise SystemExit("Failed metadata fetch")

by_norm = {("File:" + v).replace("_", " "): k for k, v in EXTRA.items()}
norm_map = {x["to"]: x["from"] for x in data.get("query", {}).get("normalized", [])}
redir_map = {x["to"]: x["from"] for x in data.get("query", {}).get("redirects", [])}

for p in data.get("query", {}).get("pages", {}).values():
    t = p.get("title", "")
    orig = t
    for _ in range(4):
        orig = redir_map.get(orig, norm_map.get(orig, orig))
    key = by_norm.get(orig.replace("_", " ")) or by_norm.get(t.replace("_", " "))
    if key and "imageinfo" in p:
        ii = p["imageinfo"][0]
        dl_url = ii.get("thumburl") or ii.get("url")
        for attempt in range(4):
            try:
                b = urllib.request.urlopen(urllib.request.Request(dl_url, headers=UA), timeout=45).read()
                im = Image.open(io.BytesIO(b)).convert("RGB")
                if im.width > 1920:
                    im = im.resize((1920, int(im.height * 1920 / im.width)), Image.LANCZOS)
                im.save(os.path.join(OUT_DIR, f"{key}.jpg"), quality=91)
                md = ii.get("extmetadata", {})
                credits[key] = {
                    "file": t[5:],
                    "licence": clean(md.get("LicenseShortName", {}).get("value", "")),
                    "author": clean(md.get("Artist", {}).get("value", "")),
                    "source": ii.get("descriptionurl", ""),
                    "size": list(im.size),
                }
                print(f"OK   {key:24s} {im.size[0]:4d}x{im.size[1]:<4d}", flush=True)
                break
            except Exception as e:
                print(f"RETRY {key}: {e}", flush=True)
                time.sleep(8 * (attempt + 1))
        time.sleep(0.55)

json.dump(credits, open(CREDITS_PATH, "w"), indent=1, ensure_ascii=False)
print(f"Total saved in credits.json: {len(credits)}", flush=True)
