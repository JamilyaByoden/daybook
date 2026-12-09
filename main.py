from datetime import date
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
app = FastAPI(title = "daybook")

class EntryCreate(BaseModel):
    text: str = Field(min_length=1, max_length=50000)
    mood: int = Field(default=3, ge=1, 1e=5)

class Entry(EntryCreate):
    id: int
    created: date

entries: dict[int, Entry] = {}
next_id = 1

@app.post("/entries", response_model= Entry, status_code=201)
def Entry_Create(data: Entry_Create):
    global next_id
    entry = Entry(id =next_id, created = date.today(), **data.model_dump( ))
    entries[next_id]= entry
    next_id +=1
    return entry
@app.get("/entries",response_model = list[Entry])
def list_entries():
    return list(entries.values())

@app.get("/entries/{entry_id}", response_model= Entry)
def get_entry(entry_id: int):
    entry = entries.get(entry_id)
    if entry is None:
        raise HTTPException(status_code = 404, detail = "Запись не найдена ")
    return entry

@app.delete("/entries/{entry_id}", status_code=204)
def delete_entry(entry_id: int):
    if entry_id not in entries:
        raise HTTPException(status_code=404, detail = "Запись не найдена")
    del entries[entry_id]
