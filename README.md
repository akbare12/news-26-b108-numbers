# The World in One Day — Thursday 26 November 2026

[![news-26-b108-numbers](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b108-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b108-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**:
**50 stories across 10 regions** — North America, South America, Europe,
Middle East, Africa, South Asia, East Asia, Southeast Asia, Oceania, Global.

## The three biggest stories

1. **Macy's 100th Thanksgiving Parade postponed [C]** — the first weather
   postponement in the parade's history. Gusts to 60 mph, wind warning from
   10:00 Thu; rescheduled Sat 28 Nov, 08:30 ET on NBC.
2. **Hormuz: IRGC claims 2 tankers hit by mines [CL]** — a supertanker
   carrying 2M barrels; UKMTO confirms a blast near a tanker west of Dubai,
   crew safe. Brent $93.8, up 0.9% on Thursday.
3. **Trump tariff salvo lands softly — markets rebound [C]** — STOXX 600
   +1.6%, MSCI global +0.4%; 14 partners named, China 20%, EU 15%; the new
   levies will not stack on July rates.

Below the heroes: 10 story cards (Gaza, Kyiv, Bogor, Netanyahu, Kim Jong Un,
SpaceX Starmind, UK migration, Russia's arms budget, Bangkok, Germany),
a world map with 10 story locations, **37 more stories** in ALSO TODAY,
a timeline strip, and a DATE CHECK box listing the stories deliberately
left out because they are not 26 Nov (COP31, Shenzhou-24, Cairo tanker,
Cartagena hostages, Australia–Solomon pact, UK energy, Huawei).

Tags on every card and ALSO item: **[C] confirmed · [R] reported ·
[CL] claim**. Claims and 25 Nov events are labelled, never shown as fact.

## Layout V104

Masthead · DATE CHECK · hero 1 + hero 2 side by side · hero 3 full-width
with chart · cards 5×2 · full-width map · ALSO in 3 columns · timeline
strip · sources footer.

## Files

- `entry.png` — the rendered image, 1024×1024, under 1 MiB.
- `gen.py` — renders `entry.png` with PIL (build time only). Carries the
  layout asserts: every text box inside its box, card deks wrap losslessly,
  map land clipped to the map box, all dots on land, labels clear of dots.
- `main.py` — stdlib-only entrypoint: copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` and verifies size, dimensions and sha256.
- `badge.svg`, `rank.svg`, `reward.svg` — make.fun badges for this entry.

## Run

```sh
python3 gen.py            # render entry.png (needs Pillow, build time only)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py   # stdlib-only copy
```

## Sources

Reuters · AP · BBC · CNN · NPR · UKMTO · ONS · KCNA · FCC · Al Jazeera.
All events are 26 Nov 2026 unless marked; the DATE CHECK box names the
near-miss stories that were checked and excluded on purpose.

## License

MIT — see `LICENSE`.
