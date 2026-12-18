"""Gera os jogos definidos em games.json a partir da PokeAPI.

Uso:
    python3 scripts/build.py            # todos os jogos
    python3 scripts/build.py sv swsh    # só os jogos indicados

Para cada jogo, escreve games/<id>/dex.json, games/<id>/sprites.png e copia
template/index.html para games/<id>/index.html. Também regenera o index.html
da raiz com a lista de jogos. Downloads ficam em .cache/ (fora do git).
"""
import html, json, os, shutil, sys, urllib.request
from PIL import Image

CACHE = ".cache"
SPRITE = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{}.png"
S, COLS = 56, 24  # tamanho da célula e colunas da sprite sheet
SPECIAL = {"mr-mime": "Mr. Mime", "mr-rime": "Mr. Rime", "mime-jr": "Mime Jr.", "type-null": "Type: Null",
           "farfetchd": "Farfetch’d", "sirfetchd": "Sirfetch’d", "porygon-z": "Porygon-Z", "ho-oh": "Ho-Oh",
           "jangmo-o": "Jangmo-o", "hakamo-o": "Hakamo-o", "kommo-o": "Kommo-o", "nidoran-f": "Nidoran♀",
           "nidoran-m": "Nidoran♂", "flabebe": "Flabébé", "wo-chien": "Wo-Chien", "chien-pao": "Chien-Pao",
           "ting-lu": "Ting-Lu", "chi-yu": "Chi-Yu"}


def pretty(slug):
    # hífen no slug vira espaço (Great Tusk, Iron Hands, Tapu Koko); nomes com hífen de verdade ficam em SPECIAL
    return SPECIAL.get(slug) or " ".join(p.capitalize() for p in slug.split("-"))


def get(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "livingDex-build"})
        with urllib.request.urlopen(req, timeout=30) as r, open(path, "wb") as f:
            f.write(r.read())
    return path


def build(gid, game):
    out = f"games/{gid}"
    dex, names, meta = {}, {}, []
    for key, pid, label, tag in game["dexes"]:
        data = json.load(open(get(f"https://pokeapi.co/api/v2/pokedex/{pid}/", f"{CACHE}/pokedex/{pid}.json")))
        rows = []
        for e in data["pokemon_entries"]:
            nid = int(e["pokemon_species"]["url"].rstrip("/").split("/")[-1])
            rows.append([e["entry_number"], nid])
            names[nid] = pretty(e["pokemon_species"]["name"])
        dex[key] = rows
        meta.append({"k": key, "name": label, "tag": tag})
        print(f"  {label}: {len(rows)}")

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
    data = {"title": game["title"], "store": game["store"], "dexes": meta,
            "dex": dex, "sp": sp, "cols": COLS, "rows": rows_n}
    json.dump(data, open(f"{out}/dex.json", "w"), ensure_ascii=False, separators=(",", ":"))
    shutil.copyfile("template/index.html", f"{out}/index.html")
    print(f"  {len(ids)} espécies -> {out}/")


def write_home(games):
    items = "\n".join(
        f'<li><a href="games/{gid}/">{html.escape(g["title"])}</a> '
        f'<span>{html.escape(" · ".join(d[2] for d in g["dexes"]))}</span></li>'
        for gid, g in games.items())
    open("index.html", "w").write(HOME.format(items=items))


HOME = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>livingDex</title>
<style>
:root{{color-scheme:light dark;--bg:light-dark(#f4fafa,#0c1a1d);--ink:light-dark(#122630,#e3f1f2);--mute:light-dark(#557079,#8fb0b5);--box:light-dark(#2fb5b0,#16585a)}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;padding:40px max(5vw,16px)}}
h1{{font-size:clamp(32px,5vw,46px);line-height:1.05;letter-spacing:-.02em;margin:0 0 24px}}
ul{{list-style:none;padding:0;margin:0;display:grid;gap:12px;max-width:640px}}
a{{display:inline-block;background:var(--box);color:#fff;font-weight:700;text-decoration:none;padding:10px 16px;border-radius:10px}}
li span{{display:block;color:var(--mute);font-size:14px;margin-top:4px}}
</style>
</head>
<body>
<h1>livingDex</h1>
<ul>
{items}
</ul>
</body>
</html>
"""


def main(ids):
    games = json.load(open("games.json"))
    for gid in ids or games:
        if gid not in games:
            sys.exit(f"jogo desconhecido: {gid} (veja games.json)")
        print(games[gid]["title"])
        build(gid, games[gid])
    write_home(games)


if __name__ == "__main__":
    main(sys.argv[1:])
