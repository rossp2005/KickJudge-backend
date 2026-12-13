from time import time
from math import ceil


ROUND_SECONDS = 120
BREAK_SECONDS = 60


# start round or break timer
def start_timer(match, now=None):
    if now is None:
        now = time()

    duration = ROUND_SECONDS

    if match.phase == "break":
        duration = BREAK_SECONDS

    match.ends_at = now + duration
    match.paused_seconds = None


# get remaining seconds
def remaining_time(match, now=None):
    if now is None:
        now = time()

    if match.paused_seconds is not None:
        return ceil(match.paused_seconds)

    if match.ends_at is None:
        return 0

    return max(0, ceil(match.ends_at - now))


# pause timer
def pause_timer(match, now=None):
    if now is None:
        now = time()

    match.paused_seconds = max(0, match.ends_at - now)
    match.ends_at = None


# resume timer
def resume_timer(match, now=None):
    if now is None:
        now = time()

    match.ends_at = now + match.paused_seconds
    match.paused_seconds = None
