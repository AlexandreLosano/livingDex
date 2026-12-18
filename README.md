# livingDex

Tracker de living dex em boxes, no mesmo formato do PC dos jogos: 30 Pokémon por box, na ordem da Pokédex regional. O que falta aparece como silhueta, o que já foi capturado aparece colorido.

A ideia é ir adicionando jogos conforme eu for jogando.

## Jogos

| Jogo | Pasta | Pokédex | Espécies únicas |
|---|---|---|---|
| Sword & Shield | `games/swsh` | Galar (400), Isle of Armor (211), Crown Tundra (210) | 584 |
| Scarlet & Violet | `games/sv` | Paldea (400), Kitakami (200), Blueberry (243) | 664 |

Em todos os jogos:

- Só entram as espécies das Pokédex do jogo, que são as que contam pro desafio do Pokémon HOME. Formas alternativas (Pikachu de boné, formas regionais) e Gigantamax ficam de fora.
- Marcar uma espécie vale pra todas as dex do jogo. Nas dex seguintes, uma etiqueta (`G`, `IA`, `P`, `K`...) mostra que ela já está numa dex anterior.
- O modo "Sem repetidos" é o layout físico: cada espécie aparece uma vez, na primeira dex em que entra, e as boxes seguem numeradas em sequência. Em Sword & Shield são 21 boxes (Galar 1–14, Isle of Armor 15–18, Crown Tundra 19–21).
- As marcações de cada jogo são independentes.

## Rodar localmente

A página carrega `dex.json` com `fetch`, então precisa de um servidor HTTP:

```bash
python3 -m http.server 8000
# abrir http://localhost:8000
```

Fora do claude.ai, as marcações ficam salvas só no `localStorage` do navegador. Quando a página roda como Artifact no claude.ai, elas também vão pra conta.

O `template/index.html` não tem `<!doctype>` nem `<head>` porque também é publicado como Artifact no claude.ai, que monta o esqueleto na publicação.

## Gerar os dados

Os dados vêm da [PokeAPI](https://pokeapi.co): a lista de cada Pokédex e os sprites. Os jogos ficam em `games.json`:

```json
"sv": {
  "title": "Scarlet & Violet",
  "store": "livingdex-sv",
  "dexes": [["paldea", 31, "Paldea", "P"], ["kitakami", 32, "Kitakami", "K"], ["blueberry", 33, "Blueberry", "B"]]
}
```

Cada item de `dexes` é `[chave, id na PokeAPI, nome da aba, etiqueta]`, na ordem do jogo. `store` é a chave onde as marcações ficam salvas; não mude depois de começar a marcar, senão o progresso some.

```bash
pip install pillow
python3 scripts/build.py          # todos os jogos
python3 scripts/build.py sv       # só um
```

O script baixa tudo pra `.cache/` (fora do git), gera `games/<id>/dex.json` e `games/<id>/sprites.png`, copia `template/index.html` pra `games/<id>/index.html` e refaz a lista de jogos no `index.html` da raiz.

A página é a mesma pra todos os jogos. Pra mudar o visual ou o comportamento, edite `template/index.html` e rode o build de novo.

Pra um jogo novo: achar os ids das Pokédex em `https://pokeapi.co/api/v2/pokedex/`, adicionar o jogo em `games.json` e rodar o build.
