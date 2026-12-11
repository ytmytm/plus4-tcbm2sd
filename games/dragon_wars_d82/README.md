# Dragon Wars for Plus/4 and TCBM2SD

Based on the original Plus/4 port of Dragon Wars, available on
[Plus/4 World](https://plus4world.powweb.com/software/Dragon_Wars).

Changes in this version

- All five disk sides combined into a single D82 image.
- All 147 numbered paragraphs built into the game, with an in-game reader.
- TCBM2SD fastloader for sector reads and writes.
- Fixed ending with TED graphics and working epilogue screens.
- Startup screen with credits to YTM/Elysium.
- Character editor for the current save, including the built-in item library.

[Download Dragon Wars (D82)](../dragon_wars.d82?raw=true).

The game runs on a stock 64 KB Plus/4. The game core has been tested on real
hardware with Arduino-based TCBM2SD. The new startup and character editor
have been verified in the emulator with the TCBM2SD backend.

Mount `dragon_wars.d82` on TCBM2SD device 8, then enter

```basic
LOAD"DRAGON WARS",8,1
RUN
```

The startup screen shows the game title and credits YTM/Elysium. Press S to
start the original intro, or E to edit the current save. Save progress using
the game's normal Save command. Saves are stored inside the mounted D82.

The character editor retains SJ/Amok's original interface and credits, with
"Patched by YTM/Elysium" on the third header row. Choose
a character with 1–4 and use its displayed editing keys. X returns to the
character list, S writes the characters to the current save after Y
confirmation, R reloads that save, and Q returns to startup after confirmation.
After returning, press S and choose Continue in the game to use the saved
characters. Save your progress in the game before restarting to use the editor.
The editor verifies its writes by reading the character sectors back.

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
