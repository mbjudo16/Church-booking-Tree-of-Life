from sqlalchemy import Column, Integer, String, Boolean, Date, Table, ForeignKey
from sqlalchemy.orm import relationship
from .db import Base

booking_rooms = Table(
    'booking_rooms', Base.metadata,
    Column('booking_id', Integer, ForeignKey('bookings.id')),
    Column('room_id', Integer, ForeignKey('rooms.id'))
)

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(String, unique=True, index=True)
    name = Column(String, default='')
    role = Column(String, default='user')

class Room(Base):
    __tablename__ = 'rooms'
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True)
    title = Column(String)
    color = Column(String)

class Booking(Base):
    __tablename__ = 'bookings'
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, index=True)
    start_time = Column(String)
    end_time = Column(String)
    organizer_name = Column(String)
    purpose = Column(String)
    notes = Column(String)
    created_by = Column(String)
    recur_weekly = Column(Boolean, default=False)
    recur_end_date = Column(Date, nullable=True)

    rooms = relationship('Room', secondary=booking_rooms)
