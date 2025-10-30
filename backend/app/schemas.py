from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class BookingCreate(BaseModel):
    date: date
    start_time: str
    end_time: str
    room_keys: List[str]
    organizer_name: str
    purpose: str
    notes: Optional[str] = ''
    recur_weekly: Optional[bool] = False
    recur_end_date: Optional[date] = None

class BookingOut(BaseModel):
    id: int
    date: date
    start_time: str
    end_time: str
    rooms: List[str]
    organizer_name: str
    purpose: str
    notes: Optional[str]
    created_by: str
    recur_weekly: bool
    recur_end_date: Optional[date]

    class Config:
        orm_mode = True
