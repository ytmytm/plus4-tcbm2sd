#!/usr/bin/env python3
"""Verify the N choice and native sector reads and writes with the trainer."""
from functools import partial

import vice_fixture
from test_vice import verify


def verify_disabled(session, work, disk, boot_end):
    verify(session, work, disk, boot_end)
    flag = vice_fixture.read_trainer_symbols()["CodewheelEnabled"]
    assert session.memory(flag, 1) == b"\x00"


if __name__ == "__main__":
    vice_fixture.boot = partial(vice_fixture.boot, codewheel="N")
    vice_fixture.run_test(verify_disabled, "trainer-no")
