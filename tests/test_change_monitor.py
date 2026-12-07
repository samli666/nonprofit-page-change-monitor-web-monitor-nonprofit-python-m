from src.change_monitor import decide_change


def test_page_change_requires_different_scraped_text() -> None:
    assert decide_change("donate", "donate").changed is False
    assert decide_change("donate", "donate now").changed is True
