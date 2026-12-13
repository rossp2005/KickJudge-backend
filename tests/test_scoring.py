from app.scoring import calculate_winner, calculate_decision


# test unanimous red win
def test_unanimous_red():
    scores = [(10, 5), (12, 8), (9, 6)]

    assert calculate_winner(scores) == "red"
    assert calculate_decision(scores) == "unanimous"


# test unanimous blue win
def test_unanimous_blue():
    scores = [(5, 10), (8, 12), (6, 9)]

    assert calculate_winner(scores) == "blue"
    assert calculate_decision(scores) == "unanimous"


# test split decision
def test_split_decision():
    scores = [(10, 8), (5, 9), (12, 10)]

    assert calculate_winner(scores) == "red"
    assert calculate_decision(scores) == "split"


# test blue split decision
def test_blue_split_decision():
    scores = [(8, 10), (9, 5), (10, 12)]

    assert calculate_winner(scores) == "blue"
    assert calculate_decision(scores) == "split"


# test draw
def test_draw():
    scores = [(10, 8), (8, 10), (10, 10)]

    assert calculate_winner(scores) == "draw"
    assert calculate_decision(scores) == "draw"


# test all judges tied
def test_all_tied():
    scores = [(10, 10), (8, 8), (12, 12)]

    assert calculate_winner(scores) == "draw"


# test majority decision
def test_majority_decision():
    scores = [(10, 8), (12, 10), (9, 9)]

    assert calculate_winner(scores) == "red"
    assert calculate_decision(scores) == "majority"


# test judges score independently
def test_independent_judges():
    scores = [(10, 9), (10, 9), (2, 20)]

    assert calculate_winner(scores) == "red"
