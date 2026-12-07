def format_score(value):
    return "0" if value == 0 else f"{value:02d}"

def test_format_score_zero():
    assert format_score(0) == "0"

def test_format_score_positive():
    assert format_score(5) == "05"
    assert format_score(18) == "18"
