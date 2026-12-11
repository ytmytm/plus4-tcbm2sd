"""Boost the live party for the assisted VICE campaign replay."""

PARTY_RECORDS = (0x3e00, 0x3e80, 0x3f00, 0x3f80, 0xbf00, 0xbf80, 0x1f80)
ATTRIBUTE_OFFSET = 0x10
LEVEL_OFFSET = 0x1d
VITALS_OFFSET = 0x21
CLASS_OFFSET = 0x29
CONDITION_OFFSET = 0x2d
ROGUE_SKILL_OFFSET = 0x66
EXTRA_ATTACKS_OFFSET = 0x69
SPELL_TRAINING_OFFSET = 0x54
ROGUE = 5
MAX_ATTRIBUTE = 99
TEST_LEVEL = 99
TEST_HIT_POINTS = 9999
TEST_SPELL_POINTS = 9999
TEST_EXTRA_ATTACKS = 99


def write(session, address, data):
    session.command(f"> ${address:04x} {data.hex(' ')}")


def boost_party(session):
    """Edit only live character combat statistics and conditions."""
    for base in PARTY_RECORDS:
        record = session.memory(base, CLASS_OFFSET + 1)
        if record[0] in (0x00, 0xff):
            continue
        write(session, base + ATTRIBUTE_OFFSET, bytes([MAX_ATTRIBUTE]) * 5)
        write(session, base + LEVEL_OFFSET, TEST_LEVEL.to_bytes(2, "little") * 2)
        write(session, base + VITALS_OFFSET,
              TEST_HIT_POINTS.to_bytes(2, "little") * 2
              + TEST_SPELL_POINTS.to_bytes(2, "little") * 2)
        write(session, base + CONDITION_OFFSET, b"\x00")
        # The combat engine adds its weapon/buff hit count to this byte.
        write(session, base + EXTRA_ATTACKS_OFFSET, bytes([TEST_EXTRA_ATTACKS]))
        if record[CLASS_OFFSET] == ROGUE:
            write(session, base + ROGUE_SKILL_OFFSET, b"\xff")


def boost_basic_magic(session, member):
    """Maximize Conjurer, Magician, Sorcerer and Wizard training for a test mage."""
    address = PARTY_RECORDS[member - 1] + SPELL_TRAINING_OFFSET
    advanced_spell = session.memory(address + 8, 1)[0] & 0x01
    # Spell IDs 0x00–0x46 are the four basic schools. Higher IDs include
    # the Chronomancer's quest spells, which the Review Board must teach.
    write(session, address, b"\xff" * 8 + bytes([0xfe | advanced_spell]))


def boost_archmage_magic(session, member):
    """Maximize ordinary Archmage training after the native class change."""
    address = PARTY_RECORDS[member - 1] + SPELL_TRAINING_OFFSET + 8
    first, second = session.memory(address, 2)
    # IDs 0x47–0x4e end immediately before the Chronomancer's spells.
    write(session, address, bytes((first | 0x01, second | 0xfe)))
