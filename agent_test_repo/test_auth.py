from auth import login


def test_login():
    assert login("admin", "123") is True