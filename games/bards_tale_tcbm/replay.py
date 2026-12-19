#!/usr/bin/env python3
"""Replay or record Plus/4 gameplay keys at the native keyboard poll."""
import argparse
from collections import deque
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
        self.session.sock.settimeout(600)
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
        if state["area"] == 1:
            state["dungeon_level"] = ram[0x1e] + 1
        return state

    def screen_text(self):
        return bitmap_text(self.session.memory(0, 0x10000), self.game)

    def panel_text(self):
        left = 21 if self.game == 1 else 16
        return "\n".join(line[left:39] for line in self.screen_text()[3:16])

    def prepare_party(self):
        # Set up level-64 test characters on the disposable run. Keep their
        # inventory and quest state, including the Old Warrior’s poison in II.
        first, count = (0xcb80, 6) if self.game == 1 else (0xb800, 7)
        ram = self.session.memory(first, count * 0x80)
        if not any(ram[offset] for offset in range(0, len(ram), 0x80)):
            raise RuntimeError("The campaign replay requires a loaded party")
        self.assisted = True
        in_battle = self.state()["battle_flag"]
        delay = 0x1a62 if self.game == 1 else 0x1d5f
        if not getattr(self, "short_test_waits", False):
            code = self.session.memory(delay, 5)
            if code not in (bytes.fromhex("a2 00 ca d0 fd"), bytes.fromhex("a2 00 a0 00 60")):
                raise RuntimeError("Unexpected native animation delay")
            self.session.command("bank ram")
            self.session.command(f"> {delay:04x} a2 00 a0 00 60")
            self.session.command(f"> {delay + 0x1f:04x} 01")
            self.session.command("bank default")
            self.short_test_waits = True
        if self.game == 2 and in_battle:
            # Preserve the target/pointer setup and empty-slot check, then
            # bypass harmful effects on party records in this test session.
            dispatch = self.session.memory(0x9edd, 9)
            if dispatch not in (bytes.fromhex("c9 80 b0 03 4c d0 9f 29 7f"),
                                bytes.fromhex("c9 80 b0 03 4c 56 a0 29 7f")):
                raise RuntimeError("Unexpected native combat damage dispatch")
            target = self.session.memory(0x9fe4, 4)
            if target not in (bytes.fromhex("a0 3e b1 58"), bytes.fromhex("4c 56 a0 58")):
                raise RuntimeError("Unexpected native party damage handler")
            if self.session.memory(0xa056, 6) != bytes.fromhex("a9 00 85 c8 18 60"):
                raise RuntimeError("Unexpected native combat alive-return path")
        self.session.command("bank ram")
        try:
            if self.game == 2 and in_battle:
                self.session.command("> 9ee1 4c d0 9f")
                # A hostile Doppelganger fights from inside the party.
                # Keep native damage in this encounter so it can be killed.
                hostile_illusion = any(ram[i] and ram[i + 0x4d] and ram[i + 0x4e]
                                       for i in range(0, len(ram), 0x80))
                self.session.command("> 9fe4 a0 3e b1" if hostile_illusion else "> 9fe4 4c 56 a0")
                self.combat_protected = not hostile_illusion
            if self.game == 2:
                # Native fastest text mode also scrolls eight pixel rows
                # per pass, rather than animating each row separately.
                self.session.command("> 88 0f")
            for offset in range(0, len(ram), 0x80):
                if not ram[offset] or ram[offset + 0x4d]:
                    continue
                if ram[offset + 0x38] >= 11:
                    # Preserve quest NPC conditions (the poisoned Old Warrior)
                    # and identity; only keep friendly companions alive.
                    if not ram[offset + 0x4e]:
                        self.session.command(f"> {first + offset + 0x30:04x} 03 e7 03 e7")
                    continue
                address = first + offset
                # The five attributes are packed into four bytes. Set each
                # to 18 and preserve the bits outside the attribute fields.
                attributes = bytes((0x94, 0x92 | (ram[offset + 0x11] & 0x20),
                                    0x94, 0x80 | (ram[offset + 0x13] & 0x3f)))
                self.session.command(f"> {address + 0x10:04x} {attributes.hex(' ')}")
                self.session.command(f"> {address + 0x20:04x} 00 40 00 40")
                if self.game == 2 and offset == 0:
                    # Enough for the native 50,000-gold Masterkey purchase.
                    self.session.command(f"> {address + 0x24:04x} 00 00 00 00 00 00 01 00 00 00 00 00")
                self.session.command(f"> {address + 0x30:04x} 03 e7 03 e7")
                self.session.command(f"> {address + 0x3e:04x} 00")
                self.session.command(f"> {address + 0x4e:04x} 00")
                if self.game == 2:
                    # The native damage loop uses +$4F as attacks minus one.
                    self.session.command(f"> {address + 0x4f:04x} 1f")
                    if in_battle:
                        # Native combat adds this per-actor bonus to both
                        # the hit roll and damage. Only boost player slots.
                        self.session.command(f"> {0x0287 + offset // 0x80:04x} 7f")
                self.session.command(f"> {address + 0x3f:04x} 14")
                if ram[offset + 0x38] == 8:
                    self.session.command(f"> {address + 0x48:04x} ff")
                if ram[offset + 0x38] == 6:
                    self.session.command(f"> {address + 0x49:04x} 40")
                if ram[offset + 0x38] in (1, 2, 3, 4, 10):
                    self.session.command(f"> {address + 0x34:04x} 03 e7 03 e7")
                    self.session.command(f"> {address + 0x40:04x} 07 07 07 07")
                    if self.game == 2:
                        self.session.command(f"> {address + 0x44:04x} 07")
        finally:
            self.session.command("bank default")

    def restore_combat_damage(self):
        if self.game == 2 and getattr(self, "combat_protected", False):
            if self.session.memory(0x9fe4, 3) == bytes.fromhex("4c 56 a0"):
                self.session.command("bank ram")
                self.session.command("> 9fe4 a0 3e b1")
                self.session.command("bank default")
            self.combat_protected = False

    def fight(self, flee=False):
        if not self.state()["battle_flag"]:
            prompt = normalized_text(self.panel_text())
            if "WANDERING CREATURE" in prompt and "EAVE IN PEACE" in prompt:
                self.send("l")
                self.settle(128)
            elif "PRESS A KEY" in prompt or "PRESS ANY KEY" in prompt:
                self.send(" ")
                self.settle(128)
            if not self.state()["battle_flag"]:
                self.restore_combat_damage()
                return
        if getattr(self, "assisted", False):
            self.prepare_party()
        first, count = (0xcb80, 6) if self.game == 1 else (0xb800, 7)
        party = self.session.memory(first, count * 0x80)
        casters = []
        for offset in range(0, len(party), 0x80):
            record = party[offset:offset + 0x80]
            if record[0] and record[0x40] >= 7:
                name = "".join(chr(byte & 0x7f) for byte in record[:16]
                               if byte not in (0, 0xff))
                casters.append(normalized_text(name))
        unknown = 0
        try_magic = True
        for _ in range(500):
            if not self.state()["battle_flag"]:
                self.restore_combat_damage()
                return
            panel = self.panel_text()
            prompt = normalized_text(panel)
            magic = getattr(self, "combat_magic", True)
            can_cast = magic and any(name + " HAS THESE OPTIONS" in prompt for name in casters)
            party = self.session.memory(first, count * 0x80)
            hostile = next((i for i in range(count)
                            if party[i * 0x80] and party[i * 0x80 + 0x4e]), None)
            if "SPEII TO CAST" in prompt:
                key = "zzgo=" if self.game == 2 else "mibl="
            elif (self.game == 2 and not flee and "(A)DVANCE" in prompt
                  and (not magic or not casters or not try_magic)):
                key = "a"
                try_magic = True
            elif "CHOOSE TO (F)IGHT" in prompt:
                key = "r" if flee else "f"
                if key == "f":
                    # Try the native ranged spells before spending a round
                    # approaching. Close the distance if enemies survive.
                    try_magic = False
            elif "(I)EAVE CHEST" in prompt:
                key = "l"
            elif "SEIECT AN OPTION" in prompt:
                if hostile is not None and "TTACK FOES" not in prompt and "(P)ARTY ATTACK" in prompt:
                    # A revealed Doppelganger fights from inside the party.
                    key = "p" + str(hostile + (self.game == 1))
                elif not flee and can_cast and "AST A SPEII" in prompt:
                    key = "c"
                else:
                    key = "a" if not flee and "TTACK FOES" in prompt else "d"
            elif "USE THESE ATTACK COMMANDS?" in prompt or "USE THESE COMMANDS?" in prompt:
                key = "y"
            elif "DO YOU WISH TO CONTINUE?" in prompt:
                key = "n"
            elif "WHICH GROUP" in prompt or "ATTACK GROUP" in prompt or "CAST AT MEMBER" in prompt:
                key = "a"
            elif "PRESS A KEY" in prompt or "PRESS ANY KEY" in prompt:
                key = " "
            else:
                unknown += 1
                # Large group spells can print many individual damage
                # messages before the next command menu appears.
                if unknown == 64:
                    raise RuntimeError(f"Unrecognized combat prompt:\n{panel}")
                # A full combat text window can wait for a key without
                # showing the usual Press-a-key label.
                self.send(" ")
                self.settle(128)
                continue
            unknown = 0
            if (key == "y" or (key == "a" and "(A)DVANCE" in prompt)) and getattr(self, "assisted", False):
                self.prepare_party()
            self.send(key)
            if key == "r":
                # If Run fails, finish the encounter instead of repeatedly
                # defending through rounds against an unavoidable guard.
                flee = False
            self.settle(128)
        raise RuntimeError(f"Combat did not finish:\n{self.panel_text()}")

    def walk(self, directions, flee=False):
        state = self.state()
        for direction in directions:
            facing = "NESW".index(direction)
            origin = (state["north"], state["east"])
            for attempt in range(64):
                turn = (facing - state["facing"]) % 4
                self.send(("=", "l", "l", "j")[turn])
                # Only a navigator that replans after each step can recover
                # the backward movement caused by fleeing.
                self.fight(flee=flee and attempt < 2)
                state = self.state()
                if (state["north"], state["east"]) != origin:
                    break
                if "(A)TTACK IT" in normalized_text(self.panel_text()):
                    self.send("a")
                    self.settle(128)
                    self.fight()
                    self.settle(96)
                    state = self.state()
                elif turn == 0:
                    self.settle(96)
                    state = self.state()
            else:
                raise RuntimeError(f"Cannot move {direction} from {origin}:\n{self.panel_text()}")

    def navigate(self, target, portals=(), avoid=(), flee=True, city=None):
        target = tuple(target)
        portals = {tuple(p[:2]): tuple(p[2:]) for p in portals}
        avoid = set(map(tuple, avoid))
        size = city["size"] if city else 22
        blocked = set(map(tuple, city["blocked"])) - {target} if city else set()
        if city:
            flee = False
        directions = ((1, 0), (0, 1), (-1, 0), (0, -1))
        for _ in range(600):
            state = self.state()
            start = state["north"], state["east"]
            if start == target:
                return
            if state["area"] != (0 if city else 1):
                raise RuntimeError(f"Dungeon navigation left its map: {state}")
            # Read again after each step: puzzle scripts can change walls.
            board = None if city else self.session.memory(0x0400 if self.game == 1 else 0xc400, 484)
            queue = deque([(start, "")])
            visited = {start}
            while queue:
                point, route = queue.popleft()
                if point == target:
                    break
                for facing, ((dn, de), shift) in enumerate(zip(directions, (0, 4, 2, 6))):
                    neighbor = (point[0] + dn) % size, (point[1] + de) % size
                    if city and (not 0 <= point[0] + dn < size or not 0 <= point[1] + de < size):
                        continue
                    wall = int(neighbor in blocked) if city else board[point[0] * size + point[1]] >> shift & 3
                    destination = neighbor if neighbor == target else portals.get(neighbor, neighbor)
                    if wall == 1 or neighbor in avoid or destination in visited:
                        continue
                    visited.add(destination)
                    queue.append((destination, route + "NESW"[facing]))
            else:
                raise RuntimeError(f"No dungeon path from {start} to {target}")
            self.walk(route[0], flee=flee)
        raise RuntimeError(f"Dungeon navigation did not reach {target}: {self.state()}")

    def visit(self, target, portals=(), avoid=()):
        # Some scripted rooms immediately push the party back. Enter once;
        # navigating until the coordinates match would repeat their events.
        board = self.session.memory(0x0400 if self.game == 1 else 0xc400, 484)
        for facing, ((dn, de), shift) in enumerate(zip(
                ((1, 0), (0, 1), (-1, 0), (0, -1)), (0, 4, 2, 6))):
            near = ((target[0] - dn) % 22, (target[1] - de) % 22)
            if board[near[0] * 22 + near[1]] >> shift & 3 == 1:
                continue
            try:
                self.navigate(near, portals, [*avoid, target])
            except RuntimeError as error:
                if "No dungeon path" in str(error):
                    continue
                raise
            for _ in range(64):
                turn = (facing - self.state()["facing"]) % 4
                if not turn:
                    self.send("=")
                    self.settle(32)
                    self.fight()
                    return
                self.send("j" if turn == 3 else "l")
                self.fight()
            raise RuntimeError(f"Cannot face scripted room {target}")
        raise RuntimeError(f"No approach to scripted room {target}")

    def cast(self, keys):
        first, count = (0xcb80, 6) if self.game == 1 else (0xb800, 7)
        party = self.session.memory(first, count * 0x80)
        for index in range(count):
            record = party[index * 0x80:(index + 1) * 0x80]
            if record[0] and record[0x38] in (1, 2, 3, 4, 10) and not record[0x4d]:
                self.send("c" + str(index + (self.game == 1)) + keys)
                return
        raise RuntimeError("No party spellcaster is available")

    def member_number(self, name):
        first, count = (0xcb80, 6) if self.game == 1 else (0xb800, 7)
        party = self.session.memory(first, count * 0x80)
        for index in range(count):
            record = party[index * 0x80:(index + 1) * 0x80]
            actual = "".join(chr(byte & 0x7f) for byte in record[:16]
                             if byte not in (0, 0xff))
            if normalized_text(actual) == normalized_text(name):
                return index + (self.game == 1)
        raise RuntimeError(f"Party member {name!r} is missing")

    def trade(self, item, to):
        first, count = (0xcb80, 6) if self.game == 1 else (0xb800, 7)
        destination = self.member_number(to) - (self.game == 1)
        party = self.session.memory(first, count * 0x80)
        for owner in range(count):
            record = party[owner * 0x80:(owner + 1) * 0x80]
            if not record[0]:
                continue
            for slot in range(8):
                if record[0x51 + slot * 2] != item:
                    continue
                if owner == destination:
                    return
                if self.game == 2 and 0x77 <= item <= 0x7d:
                    # Random loot may fill the Archmage's last slot. Keep his
                    # starting staff and every piece of the Destiny Wand.
                    inventory = party[destination * 128 + 0x51:destination * 128 + 0x60:2]
                    if 0 not in inventory:
                        loot = next(i for i in inventory if not 0x77 <= i <= 0x7d
                                    and (i != 5 or inventory.count(5) > 1))
                        self.discard(loot, to)
                for keys in (str(owner + (self.game == 1)), " ", f"t{slot + 1}",
                             str(destination + (self.game == 1)), " "):
                    self.send(keys)
                    self.settle(512)
                received = self.session.memory(first + destination * 0x80, 0x80)
                if item not in received[0x51:0x60:2]:
                    raise AssertionError(f"Item ${item:02x} was not traded to {to}")
                return
        raise RuntimeError(f"Cannot trade missing item ${item:02x}")

    def discard(self, item, member):
        first = 0xcb80 if self.game == 1 else 0xb800
        number = self.member_number(member)
        address = first + (number - (self.game == 1)) * 0x80
        record = self.session.memory(address, 0x80)
        slot = next((i for i in range(8) if record[0x51 + i * 2] == item), None)
        if slot is None:
            raise RuntimeError(f"{member} does not carry item ${item:02x}")
        for keys in (str(number), " ", f"d{slot + 1}", " "):
            self.send(keys)
            self.settle(512)
        remaining = self.session.memory(address, 0x80)[0x51:0x60:2]
        if remaining.count(item) != record[0x51:0x60:2].count(item) - 1:
            raise AssertionError(f"Item ${item:02x} was not discarded by {member}")

    def equip(self, item):
        first, count = (0xcb80, 6) if self.game == 1 else (0xb800, 7)
        party = self.session.memory(first, count * 0x80)
        for character in range(count):
            record = party[character * 0x80:(character + 1) * 0x80]
            if not record[0]:
                continue
            for slot in range(8):
                if record[0x51 + slot * 2] != item:
                    continue
                for keys in (str(character + (self.game == 1)), " ", f"e{slot + 1}", " "):
                    self.send(keys)
                    self.settle(512)
                status = self.session.memory(first + character * 0x80 + 0x50 + slot * 2, 1)[0]
                if status != 1:
                    raise AssertionError(f"Item ${item:02x} was not equipped")
                return
        raise RuntimeError(f"Cannot equip missing item ${item:02x}")

    def run(self, chapters, output):
        for index, chapter in enumerate(chapters, 1):
            if "combat_magic" in chapter:
                self.combat_magic = chapter["combat_magic"]
            keys = chapter.get("keys", "")
            if "member" in chapter:
                keys = keys.replace("@", str(self.member_number(chapter["member"])))
            stop_overlay = chapter.get("stop_overlay")
            if "equip_item" in chapter:
                self.equip(chapter["equip_item"])
            elif "trade_item" in chapter:
                self.trade(**chapter["trade_item"])
            elif "discard_item" in chapter:
                self.discard(**chapter["discard_item"])
            elif "cast" in chapter:
                self.cast(chapter["cast"])
            elif "visit" in chapter:
                self.visit(**chapter["visit"])
            elif "navigate" in chapter:
                self.navigate(**chapter["navigate"], flee=not chapter.get("fight", False))
            elif "directions" in chapter:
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
            if "items" in chapter:
                first, count = (0xcb80, 6) if self.game == 1 else (0xb800, 7)
                party = self.session.memory(first, count * 0x80)
                inventory = {party[offset + item] for offset in range(0, len(party), 0x80)
                             for item in range(0x51, 0x60, 2) if party[offset]}
                if not set(chapter["items"]).issubset(inventory):
                    raise AssertionError((chapter["name"], chapter["items"], inventory))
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
            reset_disk = bool(chapters and chapters[0].get("reset_disk"))
            boot_game(session, mounted, args.game, work, reset_disk)
            replay = Replay(session, work, args.game)
            replay.run(chapters, output)
            if args.record:
                replay.record(chapters, output)
                with args.record.open("x") as target:
                    json.dump(chapters, target, indent=2)
                    target.write("\n")


if __name__ == "__main__":
    main()
