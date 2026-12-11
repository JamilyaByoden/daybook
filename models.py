from datetime import date

from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class EntryDB(Base):
    __tablename__= "entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str]= mapped_column(Text)
    mood: Mapped[int]= mapped_column(default=3)
    created: Mapped[date] = mapped_column(default=date.today)