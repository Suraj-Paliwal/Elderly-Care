from api.safety import check_safety


def test_medical_block():
    blocked, reason = check_safety("What dosage of pill should I take?")
    assert blocked
    assert reason == "medical_advice"


def test_safe_text():
    blocked, reason = check_safety("Hello how are you?")
    assert not blocked
