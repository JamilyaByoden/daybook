from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Daybook")


class EntryCreate(BaseModel):
    text: str = Field(min_length=1, max_length=50000)
    mood: int = Field(default=3, ge=1, le=5)


class Entry(EntryCreate):
    id: int
    created: date


entries: dict[int, Entry] = {}
next_id = 1


@app.post("/entries", response_model=Entry, status_code=201)
def create_entry(data: EntryCreate):
    global next_id
    entry = Entry(id=next_id, created=date.today(), **data.model_dump())
    entries[next_id] = entry
    next_id += 1
    return entry


@app.get("/entries", response_model=list[Entry])
def list_entries():
    return list(entries.values())


@app.get("/entries/{entry_id}", response_model=Entry)
def get_entry(entry_id: int):
    entry = entries.get(entry_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return entry

@app.put("/entries/{entry_id}", response_model=Entry)
def update_entry(entry_id: int, data: EntryCreate):
    old = entries.get(entry_id)
    if old is None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    updated = Entry(id = entry_id, created = old.created, **data.model_dump())
    entries[entry_id]= updated
    return updated

@app.delete("/entries/{entry_id}", status_code=204)
def delete_entry(entry_id: int):
    if entry_id not in entries:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    del entries[entry_id]