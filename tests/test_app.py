from app.main import greeting


def test_greeting_default():
    assert greeting() == "Hello, world!"


def test_greeting_name():
    assert greeting("team") == "Hello, team!"
