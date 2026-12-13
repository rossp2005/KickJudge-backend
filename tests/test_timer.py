from types import SimpleNamespace
from app.timer import start_timer, remaining_time
from app.timer import pause_timer, resume_timer


# test two minute round
def test_round_timer():
    match = SimpleNamespace(phase="round")

    start_timer(match, now=1000)

    assert match.ends_at == 1120
    assert remaining_time(match, now=1000) == 120


# test one minute break
def test_break_timer():
    match = SimpleNamespace(phase="break")

    start_timer(match, now=1000)

    assert remaining_time(match, now=1000) == 60


# test countdown
def test_countdown():
    match = SimpleNamespace(phase="round")

    start_timer(match, now=1000)

    assert remaining_time(match, now=1030) == 90


# test timer cannot go below zero
def test_expired_timer():
    match = SimpleNamespace(phase="round")

    start_timer(match, now=1000)

    assert remaining_time(match, now=1200) == 0


# test paused timer
def test_pause_timer():
    match = SimpleNamespace(phase="round")

    start_timer(match, now=1000)
    pause_timer(match, now=1040)

    assert remaining_time(match, now=1100) == 80


# test resuming timer
def test_resume_timer():
    match = SimpleNamespace(phase="round")

    start_timer(match, now=1000)
    pause_timer(match, now=1040)
    resume_timer(match, now=1100)

    assert remaining_time(match, now=1120) == 60
