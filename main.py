from datetime import date

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import EntryDB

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