from datetime import UTC, datetime

from app.clock import SystemClock


def test_system_clock_gives_the_current_time_in_utc():
    before = datetime.now(UTC)

    now = SystemClock().now()

    assert now.tzinfo == UTC
    assert before <= now <= datetime.now(UTC)
