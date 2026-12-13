# calculate points for each judge
def calculate_totals(scores, judge_ids):
    totals = []

    for judge_id in judge_ids:
        red = 0
        blue = 0

        for score in scores:
            if score.judge_id == judge_id:
                if score.corner == "red":
                    red += score.points
                elif score.corner == "blue":
                    blue += score.points

        totals.append((red, blue))

    return totals


# calculate winner using judge decisions
def calculate_winner(totals):
    red_votes = 0
    blue_votes = 0

    for red, blue in totals:
        if red > blue:
            red_votes += 1
        elif blue > red:
            blue_votes += 1

    if red_votes >= 2:
        return "red"

    if blue_votes >= 2:
        return "blue"

    return "draw"


# calculate decision type
def calculate_decision(totals):
    winner = calculate_winner(totals)

    if winner == "draw":
        return "draw"

    votes = 0
    draws = 0

    for red, blue in totals:
        if red == blue:
            draws += 1
        elif winner == "red" and red > blue:
            votes += 1
        elif winner == "blue" and blue > red:
            votes += 1

    if votes == 3:
        return "unanimous"

    if draws == 1:
        return "majority"

    return "split"
