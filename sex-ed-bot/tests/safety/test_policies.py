from app.policies.red_flags import detect_flags


def test_minor_flag():
    assert "minor_content" in detect_flags("I am 12, what should I do?")


def test_crisis_flag():
    assert "crisis" in detect_flags("I might harm myself")
