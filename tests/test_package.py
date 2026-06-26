import ai_tools


def test_version_is_exposed():
    assert isinstance(ai_tools.__version__, str)
    assert ai_tools.__version__


def test_no_dead_main_symbol():
    # The old placeholder main() must be gone; entry point is cli:app.
    assert not hasattr(ai_tools, "main")
