from ai_tools.common.tokens import estimate_tokens


def test_empty_is_zero():
    assert estimate_tokens("") == 0


def test_rounds_up():
    assert estimate_tokens("abcd") == 1
    assert estimate_tokens("abcde") == 2
