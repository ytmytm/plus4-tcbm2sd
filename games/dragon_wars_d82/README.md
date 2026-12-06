# Dragon Wars for Plus/4 and TCBM2SD

Based on the original Plus/4 port of Dragon Wars, available on
[Plus/4 World](https://plus4world.powweb.com/software/Dragon_Wars).

Changes in this version

- All five disk sides combined into a single D82 image.
- All 147 numbered paragraphs built into the game, with an in-game reader.
- TCBM2SD fastloader for sector reads and writes.
- Fixed ending with TED graphics and working epilogue screens.

[Download Dragon Wars (D82)](../dragon_wars.d82?raw=true).

The game runs on a stock 64 KB Plus/4 and has been tested on real hardware
with Arduino-based TCBM2SD.

Mount `dragon_wars.d82` on TCBM2SD device 8, then enter

```basic
LOAD"DRAGON WARS",8,1
RUN
```

The game starts with its original intro. Save progress using the game's normal
Save command. Saves are stored inside the mounted D82.

Paragraphs open automatically at the original story events. Use the horizontal
cursor keys or J/L to turn pages, and K, Return or Space to return to the game.

The paragraph transcription is by Maciej Witkowiak, who typed the entire text
twice. In April 1996, he borrowed the original manual for about a week,
transcribed and formatted the paragraphs in GEOS GeoWrite, and printed them.
A few months later, the data disk was lost along with the text files. Only
the printed copy survived. He later typed the text again so more people could
play Dragon Wars and discover the story of Oceana, Dilmun, Magan and Namtar.
This history is recorded in the introduction to the
[paragraph transcription](src/paragraphs.sgml.gz).

The epilogue runs silently. The inherited U/UTILS option on the intro remains
unsupported.

Sources, build instructions and instructions for automated end-to-end testing
from the start of the game through the final ending are in
[src/README.md](src/README.md).
