from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from . import models, schemas, timer
from .dependencies import get_db, require_admin, require_judge, JUDGES
from .scoring import calculate_totals, calculate_winner, calculate_decision


router = APIRouter(prefix="/matches", tags=["Matches"])
admin = Depends(require_admin)


# get match from database
def find_match(match_id, db):
    match = db.query(models.Match).filter(
        models.Match.id == match_id
    ).first()

    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")

    return match


# check match is active
def active_match(match_id, db):
    match = find_match(match_id, db)

    if match.status != "active":
        raise HTTPException(status_code=400, detail="Match not active")

    return match


# get three fixed judge accounts
def get_judges(db):
    judges = []

    for username in JUDGES:
        judge = db.query(models.User).filter(
            models.User.username == username,
            models.User.role == "judge"
        ).first()

        if judge is None:
            raise HTTPException(status_code=400, detail="Judge missing")

        judges.append(judge)

    return judges


# get scores for each judge
def get_totals(match_id, db):
    judges = get_judges(db)

    scores = db.query(models.Score).filter(
        models.Score.match_id == match_id
    ).all()

    return calculate_totals(scores, [judge.id for judge in judges])


# create match
@router.post(
    "", status_code=201,
    response_model=schemas.MatchResponse,
    dependencies=[admin]
)
def create_match(data: schemas.MatchCreate, db: Session = Depends(get_db)):
    if data.red_fighter_id == data.blue_fighter_id:
        raise HTTPException(status_code=400, detail="Choose two fighters")

    for fighter_id in [data.red_fighter_id, data.blue_fighter_id]:
        if db.get(models.Fighter, fighter_id) is None:
            raise HTTPException(status_code=404, detail="Fighter not found")

    match = models.Match(**data.model_dump())

    db.add(match)
    db.commit()
    db.refresh(match)

    return match


# get match history
@router.get("", response_model=list[schemas.MatchResponse])
def get_matches(db: Session = Depends(get_db)):
    return db.query(models.Match).order_by(
        models.Match.id.desc()
    ).all()


# get active match
@router.get("/active", response_model=schemas.MatchResponse | None)
def get_active_match(db: Session = Depends(get_db)):
    return db.query(models.Match).filter(
        models.Match.status == "active"
    ).first()


# get match details
@router.get("/{match_id}", response_model=schemas.MatchResponse)
def get_match(match_id: int, db: Session = Depends(get_db)):
    return find_match(match_id, db)


# delete pending match
@router.delete("/{match_id}", dependencies=[admin])
def delete_match(match_id: int, db: Session = Depends(get_db)):
    match = find_match(match_id, db)

    if match.status != "pending":
        raise HTTPException(status_code=400, detail="Match already started")

    db.delete(match)
    db.commit()

    return {"message": "Match deleted"}


# start match
@router.post("/{match_id}/start", dependencies=[admin])
def start_match(match_id: int, db: Session = Depends(get_db)):
    match = find_match(match_id, db)

    if match.status != "pending" or get_active_match(db):
        raise HTTPException(status_code=400, detail="Cannot start match")

    get_judges(db)

    match.status = "active"
    match.phase = "round"

    timer.start_timer(match)

    db.commit()

    return {"message": "Match started"}


# pause timer
@router.post("/{match_id}/pause", dependencies=[admin])
def pause_match(match_id: int, db: Session = Depends(get_db)):
    match = active_match(match_id, db)

    if match.ends_at is None or timer.remaining_time(match) == 0:
        raise HTTPException(status_code=400, detail="Cannot pause timer")

    timer.pause_timer(match)

    db.commit()

    return {"message": "Timer paused"}


# resume timer
@router.post("/{match_id}/resume", dependencies=[admin])
def resume_match(match_id: int, db: Session = Depends(get_db)):
    match = active_match(match_id, db)

    if match.paused_seconds is None:
        raise HTTPException(status_code=400, detail="Timer not paused")

    timer.resume_timer(match)

    db.commit()

    return {"message": "Timer resumed"}


# move to break or next round
@router.post("/{match_id}/next", dependencies=[admin])
def next_stage(match_id: int, db: Session = Depends(get_db)):
    match = active_match(match_id, db)

    if timer.remaining_time(match) > 0:
        raise HTTPException(status_code=400, detail="Timer still running")

    if match.phase == "round":
        if match.current_round == match.rounds:
            raise HTTPException(status_code=400, detail="Finish match")

        match.phase = "break"

    else:
        match.current_round += 1
        match.phase = "round"

    timer.start_timer(match)

    db.commit()

    return {"message": "Next stage started"}


# check scoring is allowed
def check_scoring(match):
    if (
        match.phase != "round"
        or match.paused_seconds is not None
        or timer.remaining_time(match) == 0
    ):
        raise HTTPException(status_code=400, detail="Scoring closed")


# submit points
@router.post(
    "/{match_id}/scores",
    status_code=201,
    response_model=schemas.ScoreResponse
)
def submit_score(
    match_id: int,
    data: schemas.ScoreCreate,
    user: models.User = Depends(require_judge),
    db: Session = Depends(get_db)
):
    match = active_match(match_id, db)

    check_scoring(match)

    if data.round_number != match.current_round:
        raise HTTPException(status_code=400, detail="Incorrect round")

    score = models.Score(
        match_id=match_id,
        judge_id=user.id,
        **data.model_dump()
    )

    db.add(score)
    db.commit()
    db.refresh(score)

    return score


# undo own last score
@router.delete("/{match_id}/scores/undo")
def undo_score(
    match_id: int,
    user: models.User = Depends(require_judge),
    db: Session = Depends(get_db)
):
    match = active_match(match_id, db)

    check_scoring(match)

    score = db.query(models.Score).filter(
        models.Score.match_id == match_id,
        models.Score.judge_id == user.id,
        models.Score.round_number == match.current_round
    ).order_by(models.Score.id.desc()).first()

    if score is None:
        raise HTTPException(status_code=404, detail="No score to undo")

    db.delete(score)
    db.commit()

    return {"message": "Score removed"}


# get own scores
@router.get("/{match_id}/my-scores",
            response_model=list[schemas.ScoreResponse])
def my_scores(
    match_id: int,
    user: models.User = Depends(require_judge),
    db: Session = Depends(get_db)
):
    find_match(match_id, db)

    return db.query(models.Score).filter(
        models.Score.match_id == match_id,
        models.Score.judge_id == user.id
    ).all()


# get live scoreboard
@router.get("/{match_id}/scoreboard")
def scoreboard(match_id: int, db: Session = Depends(get_db)):
    match = find_match(match_id, db)

    red = db.get(models.Fighter, match.red_fighter_id)
    blue = db.get(models.Fighter, match.blue_fighter_id)

    totals = get_totals(match_id, db)

    judge_scores = []

    for judge, total in zip(JUDGES, totals):
        judge_scores.append({
            "judge": judge,
            "red": total[0],
            "blue": total[1]
        })

    return {
        "match_id": match.id,
        "red_fighter": red.name,
        "blue_fighter": blue.name,
        "round": match.current_round,
        "rounds": match.rounds,
        "status": match.status,
        "phase": match.phase,
        "remaining_seconds": timer.remaining_time(match),
        "paused": match.paused_seconds is not None,
        "judge_scores": judge_scores,
        "red_votes": sum(r > b for r, b in totals),
        "blue_votes": sum(b > r for r, b in totals),
        "winner": match.winner,
        "decision": match.decision
    }


# finish match and calculate winner
@router.post("/{match_id}/finish", dependencies=[admin])
def finish_match(match_id: int, db: Session = Depends(get_db)):
    match = active_match(match_id, db)

    if (
        match.current_round != match.rounds
        or match.phase != "round"
        or timer.remaining_time(match) > 0
    ):
        raise HTTPException(status_code=400, detail="Match not finished")

    totals = get_totals(match_id, db)

    match.winner = calculate_winner(totals)
    match.decision = calculate_decision(totals)
    match.status = "finished"
    match.ends_at = None
    match.paused_seconds = None

    db.commit()

    return {
        "winner": match.winner,
        "decision": match.decision
    }
