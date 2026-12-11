#!/usr/bin/env python3
"""Replay or record Plus/4 gameplay keys at the native keyboard poll."""
import argparse
import json
from pathlib import Path
import tempfile

from test_vice import ROOT, boot_game, mounted_game

POLL = {1: 0x19a2, 2: 0x1c8e}
BITMAP_TEXT = {1: (0x15ce, 0xc900), 2: (0x1839, 0xb600)}
SPECIAL_KEYS = {" ": 0xa0, "=": 0x8d, "_": 0x9b, "*": 0xaa, "+": 0x95, "-": 0x88}


def key_code(key):
    if key in SPECIAL_KEYS:
        return SPECIAL_KEYS[key]
    if key.isascii() and key.isalnum():
        return ord(key.upper()) | 0x80
    raise ValueError(f"Unknown key {key!r}")


def bitmap_text(ram, game):
    font, rows = BITMAP_TEXT[game]
    glyphs = {}
    for code in range(32, 128):
        start = font + (code - 32) * 8
        bitmap = ram[start:start + 8]
        glyphs.setdefault(bitmap, chr(code))
        glyphs.setdefault(bytes(bit ^ 0xff for bit in bitmap), chr(code))
    lines = []
    for row in range(0, 25 * 8, 8):
        start = ram[rows + row] | ram[rows + 0x100 + row] << 8
        lines.append("".join(glyphs.get(ram[cell:cell + 8], "?")
                             for cell in range(start, start + 40 * 8, 8)))
    return lines


def normalized_text(text):
    # The original fonts use identical bitmaps for I, l, and 1 written with the same strokes.
    return " ".join(text.upper().translate(str.maketrans("L10", "IIO")).split())


class Replay:
    def __init__(self, session, work, game):
        self.session = session
        self.work = work
        self.game = game
        self.poll = POLL[game]
        (work / "key.txt").unlink()
        session.run_until(None, [self.poll], 90)

    def resume(self):
        self.session.sock.sendall(b"x\n")
        self.session.sock.settimeout(90)
        reply = bytearray()
        prompt = f"(C:${self.poll:04x}) ".encode()
        while not reply.endswith(prompt):
            chunk = self.session.sock.recv(16384)
            if not chunk:
                raise RuntimeError("VICE disconnected before the next keyboard poll")
            reply.extend(chunk)

    def send(self, keys):
        for key in keys:
            # $2a is the pending key after the game has scanned the matrix.
            self.session.command(f"> 2a {key_code(key):02x}")
            self.resume()

    def settle(self, polls):
        if polls:
            # Boot clears its checkpoints before installing this single one.
            self.session.command(f"ignore 1 ${polls:x}")
            self.resume()

    def state(self):
        ram = self.session.memory(0, 0xe1)
        state = {
            "north": ram[0x28],
            "east": ram[0x29],
            "facing": ram[0x24],
            "area": ram[0xd4],
            "overlay": ram[0xe0],
            "battle_flag": ram[0x27],
        }
        if self.game == 2 and state["area"] == 1:
            state["dungeon_level"] = ram[0x1e] + 1
        return state

    def screen_text(self):
        return bitmap_text(self.session.memory(0, 0x10000), self.game)

    def panel_text(self):
        left = 21 if self.game == 1 else 16
        return "\n".join(line[left:39] for line in self.screen_text()[3:16])

    def prepare_party(self):
        # Set up level-64 test characters on the disposable run. Keep their
        # inventory, condition and all quest state as loaded by the game.
        first, count = (0xcb80, 6) if self.game == 1 else (0xb800, 7)
        ram = self.session.memory(first, count * 0x80)
        if any(not ram[offset] for offset in range(0, len(ram), 0x80)):
            raise RuntimeError("The campaign replay requires the complete starting party")
        self.session.command("bank ram")
        try:
            for offset in range(0, len(ram), 0x80):
                address = first + offset
                # The five attributes are packed into four bytes. Set each
                # to 18 and preserve the bits outside the attribute fields.
                attributes = bytes((0x94, 0x92 | (ram[offset + 0x11] & 0x20),
                                    0x94, 0x80 | (ram[offset + 0x13] & 0x3f)))
                self.session.command(f"> {address + 0x10:04x} {attributes.hex(' ')}")
                self.session.command(f"> {address + 0x20:04x} 00 40 00 40")
                self.session.command(f"> {address + 0x30:04x} 03 e7 03 e7")
                self.session.command(f"> {address + 0x3f:04x} 14")
                if ram[offset + 0x38] == 8:
                    self.session.command(f"> {address + 0x48:04x} ff")
                if ram[offset + 0x38] in (3, 4):
                    self.session.command(f"> {address + 0x34:04x} 03 e7 03 e7")
                    self.session.command(f"> {address + 0x40:04x} 07 07 07 07")
        finally:
            self.session.command("bank default")

    def fight(self, flee=False):
        if not self.state()["battle_flag"]:
            prompt = normalized_text(self.panel_text())
            if "WANDERING CREATURE" in prompt and "EAVE IN PEACE" in prompt:
                self.send("l")
                self.settle(128)
            elif "PRESS A KEY" in prompt or "PRESS ANY KEY" in prompt:
                self.send(" ")
                self.settle(128)
        unknown = 0
        for _ in range(240):
            if not self.state()["battle_flag"]:
                return
            panel = self.panel_text()
            prompt = normalized_text(panel)
            if "SPEII TO CAST" in prompt:
                key = "dest=" if self.game == 1 else "mibl="
            elif self.game == 2 and not flee and "(A)DVANCE" in prompt:
                key = "a"
            elif "CHOOSE TO (F)IGHT" in prompt:
                key = "r" if flee else "f"
            elif "(I)EAVE CHEST" in prompt:
                key = "l"
            elif "SEIECT AN OPTION" in prompt:
                if not flee and "AST A SPEII" in prompt:
                    key = "c"
                else:
                    key = "a" if not flee and "TTACK FOES" in prompt else "d"
            elif "USE THESE ATTACK COMMANDS?" in prompt or "USE THESE COMMANDS?" in prompt:
                key = "y"
            elif "WHICH GROUP" in prompt or "ATTACK GROUP" in prompt or "CAST AT MEMBER" in prompt:
                key = "a"
            elif "PRESS A KEY" in prompt or "PRESS ANY KEY" in prompt:
                key = " "
            else:
                unknown += 1
                if unknown == 8:
                    raise RuntimeError(f"Unrecognized combat prompt:\n{panel}")
                self.settle(128)
                continue
            unknown = 0
            self.send(key)
            if key == "r":
                # Scripted encounters can refuse escape. Fight if the
                # attempt leaves us in combat instead of defending forever.
                flee = False
            self.settle(128)
        raise RuntimeError(f"Combat did not finish:\n{self.panel_text()}")

    def walk(self, directions):
        state = self.state()
        for direction in directions:
            facing = "NESW".index(direction)
            origin = (state["north"], state["east"])
            for attempt in range(12):
                turn = (facing - state["facing"]) % 4
                self.send(("=", "l", "l", "j")[turn])
                self.fight(flee=attempt < 2)
                state = self.state()
                if (state["north"], state["east"]) != origin:
                    break
                if turn == 0:
                    self.settle(96)
                    state = self.state()
            else:
                raise RuntimeError(f"Cannot move {direction} from {origin}:\n{self.panel_text()}")

    def run(self, chapters, output):
        for index, chapter in enumerate(chapters, 1):
            keys = chapter.get("keys", "")
            stop_overlay = chapter.get("stop_overlay")
            if "directions" in chapter:
                self.walk(chapter["directions"])
            elif chapter.get("flee") or stop_overlay is not None:
                for key in keys:
                    self.send(key)
                    if chapter.get("flee"):
                        self.fight(flee=True)
                    if stop_overlay is not None and self.state()["overlay"] == stop_overlay:
                        break
            else:
                self.send(keys)
            self.settle(chapter.get("wait_polls", 0))
            if chapter.get("fight"):
                self.fight()
            actual = self.state()
            if output:
                self.screenshot(output / f"{index:03d}.png")
            expected = chapter["state"]
            if any(actual[field] != value for field, value in expected.items()):
                raise AssertionError((chapter["name"], expected, actual))
            if "text" in chapter:
                panel = self.panel_text()
                if normalized_text(chapter["text"]) not in normalized_text(panel):
                    raise AssertionError((chapter["name"], chapter["text"], panel))
            if chapter.get("prepare_party"):
                self.prepare_party()
            print(f"{chapter['name']} {actual}", flush=True)

    def screenshot(self, path):
        self.session.command(f'screenshot "{path}" 2')

    def record(self, chapters, output):
        print("Enter keys, using = for Return, _ for Escape and +/- for spell offsets.")
        print("/512 waits for 512 polls. EOF saves the route.")
        while True:
            try:
                keys = input("keys> ")
            except EOFError:
                return
            if keys == "/text":
                print("\n".join(self.screen_text()))
                continue
            chapter = {"keys": keys}
            if keys.startswith("/"):
                chapter = {"keys": "", "wait_polls": int(keys[1:])}
                self.settle(chapter["wait_polls"])
            else:
                self.send(keys)
            state = self.state()
            print(state)
            index = len(chapters) + 1
            if output:
                self.screenshot(output / f"{index:03d}.png")
            try:
                name = input("checkpoint> ")
            except EOFError:
                name = f"Checkpoint {index}"
            chapters.append({"name": name, **chapter, "state": state})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vice_project", type=Path)
    parser.add_argument("game", type=int, choices=(1, 2))
    parser.add_argument("--vice-data", type=Path, default=Path("/usr/local/share/vice"))
    parser.add_argument("--route", type=Path, help="route to replay before recording")
    parser.add_argument("--record", type=Path, help="record more chapters to a new route file")
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()

    route = args.route
    if route is None and not args.record:
        route = ROOT / "routes" / f"bardstale{args.game}.json"
    chapters = json.loads(route.read_text()) if route else []
    if not chapters and not args.record:
        parser.error(f"No checkpoints in {route}")
    if args.record and args.record.exists():
        parser.error("Choose a new file for the recording")
    output = args.screenshots.resolve() if args.screenshots else None
    if output:
        output.mkdir(parents=True, exist_ok=True)
    suffix = "d80" if args.game == 1 else "d82"
    image = ROOT / f"bardstale{args.game}-tcbmfast.{suffix}"
    with tempfile.TemporaryDirectory(prefix="bards-tale-replay-") as temp:
        work = Path(temp)
        with mounted_game(args.vice_project, args.vice_data, image, work) as (session, mounted):
            boot_game(session, mounted, args.game, work)
            replay = Replay(session, work, args.game)
            replay.run(chapters, output)
            if args.record:
                replay.record(chapters, output)
                with args.record.open("x") as target:
                    json.dump(chapters, target, indent=2)
                    target.write("\n")


if __name__ == "__main__":
    main()
