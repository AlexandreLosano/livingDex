# livingDex

Tracker de living dex em boxes, no mesmo formato do PC dos jogos: 30 Pokémon por box, na ordem da Pokédex regional. O que falta aparece como silhueta, o que já foi capturado aparece colorido.

A ideia é ir adicionando jogos conforme eu for jogando. Por enquanto tem só Sword & Shield.

## Jogos

| Jogo | Pasta | Pokédex | Espécies únicas |
|---|---|---|---|
| Sword & Shield | `games/swsh` | Galar (400), Isle of Armor (211), Crown Tundra (210) | 584 |

### Sword & Shield

- Só entram as espécies das três Pokédex, que são as que contam pro desafio do Pokémon HOME. Formas alternativas, Pikachu de boné e Gigantamax ficam de fora.
- Marcar uma espécie vale pras três dex. Nas expansões, uma etiqueta (`G` ou `IA`) mostra que ela já está numa dex anterior.
- O modo "Sem repetidos" é o layout físico: cada espécie aparece uma vez, e as boxes vão de 1 a 21 (Galar 1–14, Isle of Armor 15–18, Crown Tundra 19–21).

## Rodar localmente

A página carrega `dex.json` com `fetch`, então precisa de um servidor HTTP:

```bash
cd games/swsh
python3 -m http.server 8000
# abrir http://localhost:8000
```

Fora do claude.ai, as marcações ficam salvas só no `localStorage` do navegador. Quando a página roda como Artifact no claude.ai, elas também vão pra conta.

O `index.html` não tem `<!doctype>` nem `<head>` porque é a fonte do Artifact, que monta o esqueleto na publicação.

## Gerar os dados de um jogo

Os dados vêm da [PokeAPI](https://pokeapi.co): a lista de cada Pokédex e os sprites. O script baixa tudo pra `.cache/` (fora do git) e gera `dex.json` e uma sprite sheet `sprites.png`.

```bash
pip install pillow
python3 scripts/build.py games/swsh galar=27 armor=28 tundra=29
```

Cada `chave=id` é uma Pokédex da PokeAPI, na ordem do jogo. A chave precisa bater com as abas definidas no `index.html` (constante `DEX`).

Pra um jogo novo: descobrir os ids em `https://pokeapi.co/api/v2/pokedex/`, rodar o script numa pasta nova em `games/` e copiar o `index.html`, ajustando a constante `DEX`.
