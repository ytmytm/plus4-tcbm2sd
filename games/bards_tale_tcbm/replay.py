#!/usr/bin/env python3
"""Replay or record Plus/4 gameplay keys at the native keyboard poll."""
import argparse
import json
from pathlib import Path
import tempfile

from test_vice import ROOT, boot_game, mounted_game

POLL = {1: 0x19a2, 2: 0x1c8e}
SPECIAL_KEYS = {" ": 0xa0, "=": 0x8d, "_": 0x9b, "*": 0xaa}


def key_code(key):
    if key in SPECIAL_KEYS:
        return SPECIAL_KEYS[key]
    if key.isascii() and key.isalnum():
        return ord(key.upper()) | 0x80
    raise ValueError(f"Unknown key {key!r}")


class Replay:
    def __init__(self, session, work, game):
        self.session = session
        self.work = work
        self.poll = POLL[game]
        (work / "key.txt").unlink()
        session.run_until(None, [self.poll], 90)

    def resume(self):
        self.session.sock.sendall(b"x\n")
        self.session.sock.settimeout(45)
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
        return {
            "north": ram[0x28],
            "east": ram[0x29],
            "facing": ram[0x24],
            "area": ram[0xd4],
            "overlay": ram[0xe0],
            "battle_flag": ram[0x27],
        }

    def run(self, chapters, output):
        for index, chapter in enumerate(chapters, 1):
            self.send(chapter["keys"])
            self.settle(chapter.get("wait_polls", 0))
            actual = self.state()
            if output:
                self.screenshot(output / f"{index:03d}.png")
            expected = chapter["state"]
            if any(actual[field] != value for field, value in expected.items()):
                raise AssertionError((chapter["name"], expected, actual))
            print(f"{chapter['name']} {actual}", flush=True)

    def screenshot(self, path):
        self.session.command(f'screenshot "{path}" 2')

    def record(self, chapters, output):
        print("Enter keys, using = for Return and _ for Escape. /512 waits for 512 polls. EOF saves the route.")
        while True:
            try:
                keys = input("keys> ")
            except EOFError:
                return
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
