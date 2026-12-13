from datetime import date

from sqlalchemy import ForeignKey, Text, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

class EntryDB(Base):
    __tablename__= "entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str]= mapped_column(Text)
    mood: Mapped[int]= mapped_column(default=3)
    created: Mapped[date] = mapped_column(default=date.today)
class GoalDB(Base):
    __tablename__ = "goals"

    id: Mapped[int] = mapped_column
    title: Mapped[str]
    target_amount: Mapped[int]
    created: Mapped[date] = mapped_column(default=date.today)

    deposits: Mapped[list["DepositDB"]]= relationship(
        back_populates="goals",
        cascade = "all, delete-orphan",
    )
    tasks: Mapped[list["TaskDB"]] = relationship(
        back_populates= "goal", cascade="all, delete-orphan"
    )
    @property
    def saved_amount(self)-> int:
        return sum(d.amount for d in self.deposits)

    class DepositDB(Base):
        
        id: Mapped[int] = mapped_column(primary_key=True)
        goal_id: Mapped[int] = mapped_column(ForeignKey("goals.id"))
        amount: Mapped[int]
        created: Mapped[date] = mapped_column(default=date.today)

        goal: Mapped["GoalDB"] = relationship(back_populates="deposits")
    class TaskDB(Base):
        __tablename__= "tasks"

        id: Mapped[int]= mapped_column(primary_key = True)
        goal_id: Mapped[int] = mapped_column(ForeignKey("goals.id"))
        title: Mapped[str] = mapped_column(String(200))
        done: Mapped[bool] = mapped_column(default=False)

        goal: Mapped["GoalDB"] = relationship(back_populates = "tasks")
