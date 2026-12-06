"""Gera dex.json e sprites.png de um jogo a partir da PokeAPI.

Uso:
    python3 scripts/build.py games/swsh galar=27 armor=28 tundra=29

Cada argumento chave=id é uma Pokédex da PokeAPI, na ordem em que aparece no jogo.
Downloads ficam em .cache/ (fora do git).
"""
import base64, io, json, os, sys, urllib.request
from PIL import Image

CACHE = ".cache"
SPRITE = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{}.png"
S, COLS = 56, 24  # tamanho da célula e colunas da sprite sheet
SPECIAL = {"mr-mime": "Mr. Mime", "mr-rime": "Mr. Rime", "mime-jr": "Mime Jr.", "type-null": "Type: Null",
           "farfetchd": "Farfetch’d", "sirfetchd": "Sirfetch’d", "porygon-z": "Porygon-Z", "ho-oh": "Ho-Oh",
           "jangmo-o": "Jangmo-o", "hakamo-o": "Hakamo-o", "kommo-o": "Kommo-o", "nidoran-f": "Nidoran♀",
           "nidoran-m": "Nidoran♂", "flabebe": "Flabébé"}


def pretty(slug):
    return SPECIAL.get(slug) or "-".join(p.capitalize() for p in slug.split("-")).replace("Tapu-", "Tapu ")


def get(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "livingDex-build"})
        with urllib.request.urlopen(req, timeout=30) as r, open(path, "wb") as f:
            f.write(r.read())
    return path


def main(out, specs):
    dex, names = {}, {}
    for spec in specs:
        key, pid = spec.split("=")
        data = json.load(open(get(f"https://pokeapi.co/api/v2/pokedex/{pid}/", f"{CACHE}/pokedex/{pid}.json")))
        rows = []
        for e in data["pokemon_entries"]:
            nid = int(e["pokemon_species"]["url"].rstrip("/").split("/")[-1])
            rows.append([e["entry_number"], nid])
            names[nid] = pretty(e["pokemon_species"]["name"])
        dex[key] = rows
        print(f"{key}: {data['name']} ({len(rows)})")

    ids = sorted(names)
    rows_n = -(-len(ids) // COLS)
    sheet = Image.new("RGBA", (COLS * S, rows_n * S), (0, 0, 0, 0))
    sp = {}
    for i, nid in enumerate(ids):
        im = Image.open(get(SPRITE.format(nid), f"{CACHE}/sprites/{nid}.png")).convert("RGBA")
        if im.getbbox():
            im = im.crop(im.getbbox())
        im.thumbnail((S - 4, S - 4), Image.NEAREST)
        x, y = (i % COLS) * S, (i // COLS) * S
        sheet.paste(im, (x + (S - im.width) // 2, y + (S - im.height) // 2))
        sp[nid] = {"n": names[nid], "i": i}

    os.makedirs(out, exist_ok=True)
    sheet.quantize(255, method=Image.Quantize.FASTOCTREE).save(f"{out}/sprites.png", optimize=True)
    json.dump({"dex": dex, "sp": sp, "cols": COLS, "rows": rows_n}, open(f"{out}/dex.json", "w"), separators=(",", ":"))
    print(f"{len(ids)} espécies -> {out}/dex.json, {out}/sprites.png")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
