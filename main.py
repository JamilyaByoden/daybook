from datetime import date

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import EntryDB, DepositDB, GoalDB

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Daybook")


class EntryCreate(BaseModel):
    text: str = Field(min_length=1, max_length=50000)
    mood: int = Field(default=3, ge=1, le=5)


class Entry(EntryCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created: date


@app.post("/entries", response_model=Entry, status_code=201)
def create_entry(data: EntryCreate, db: Session = Depends(get_db)):
    entry = EntryDB(**data.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@app.get("/entries", response_model=list[Entry])
def list_entries(
    mood: int | None = Query(default=None, ge=1, le=5),
    db: Session = Depends(get_db),
):
    query = select(EntryDB)
    if mood is not None:
        query = query.where(EntryDB.mood == mood)
    return db.scalars(query).all()


@app.get("/entries/{entry_id}", response_model=Entry)
def get_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.get(EntryDB, entry_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return entry


@app.put("/entries/{entry_id}", response_model=Entry)
def update_entry(
    entry_id: int,
    data: EntryCreate,
    db: Session = Depends(get_db),
):
    entry = db.get(EntryDB, entry_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    entry.text = data.text
    entry.mood = data.mood
    db.commit()
    db.refresh(entry)
    return entry


@app.delete("/entries/{entry_id}", status_code=204)
def delete_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.get(EntryDB, entry_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    db.delete(entry)
    db.commit()
class GoalCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    target_amount: int = Field(gt=0)


class Goal(GoalCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    saved_amount: int
    created: date


class DepositCreate(BaseModel):
    amount: int = Field(gt=0)


class Deposit(DepositCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    goal_id: int
    created: date


def get_goal_or_404(goal_id: int, db: Session) -> GoalDB:
    goal = db.get(GoalDB, goal_id)
    if goal is None:
        raise HTTPException(status_code=404, detail="Цель не найдена")
    return goal


@app.post("/goals", response_model=Goal, status_code=201)
def create_goal(data: GoalCreate, db: Session = Depends(get_db)):
    goal = GoalDB(**data.model_dump())
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal


@app.get("/goals", response_model=list[Goal])
def list_goals(db: Session = Depends(get_db)):
    return db.scalars(select(GoalDB)).all()


@app.get("/goals/{goal_id}", response_model=Goal)
def get_goal(goal_id: int, db: Session = Depends(get_db)):
    return get_goal_or_404(goal_id, db)


@app.delete("/goals/{goal_id}", status_code=204)
def delete_goal(goal_id: int, db: Session = Depends(get_db)):
    goal = get_goal_or_404(goal_id, db)
    db.delete(goal)
    db.commit()


@app.post("/goals/{goal_id}/deposits", response_model=Deposit, status_code=201)
def add_deposit(
    goal_id: int,
    data: DepositCreate,
    db: Session = Depends(get_db),
):
    goal = get_goal_or_404(goal_id, db)
    deposit = DepositDB(goal_id=goal.id, amount=data.amount)
    db.add(deposit)
    db.commit()
    db.refresh(deposit)
    return deposit


@app.get("/goals/{goal_id}/deposits", response_model=list[Deposit])
def list_deposits(goal_id: int, db: Session = Depends(get_db)):
    goal = get_goal_or_404(goal_id, db)
    return goal.deposits