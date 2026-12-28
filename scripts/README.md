# How the art works

- `draw_map.py` draws `assets/marauders-map.svg` from live GitHub data. The workflow runs it daily.
- `draw_art.py` draws every other image. Edit the words in it, then run `python3 scripts/draw_art.py`.
- `ink.py` holds the shared drawing helpers. Only the Python standard library is needed.

`glyphs.json` holds letter outlines derived from [Cinzel](https://github.com/google/fonts/tree/main/ofl/cinzel),
[Cinzel Decorative](https://github.com/google/fonts/tree/main/ofl/cinzeldecorative) and
[IM Fell English](https://github.com/google/fonts/tree/main/ofl/imfellenglish), all under the
[SIL Open Font License 1.1](https://openfontlicense.org).
