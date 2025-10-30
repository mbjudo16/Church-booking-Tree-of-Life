import os
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session
from .db import Base, engine, get_db
from .models import User, Room, Booking
from .schemas import BookingCreate
from .telegram_auth import verify_telegram_initdata

Base.metadata.create_all(bind=engine)
app = FastAPI()
app.mount('/webapp', StaticFiles(directory='static', html=True), name='webapp')

def seed_rooms(db: Session):
    rooms = [
        {'key':'zal','title':'Зал','color':'#D2B48C'},
        {'key':'kafe','title':'Кафе','color':'#F5F5F5'},
        {'key':'pastorskaya','title':'Пасторская','color':'#EDEDED'},
        {'key':'detskaya','title':'Детская','color':'#FFE4E1'},
        {'key':'momroom','title':'Комната матери и ребенка','color':'#FFF8E1'},
    ]
    for r in rooms:
        if not db.query(Room).filter(Room.key==r['key']).first():
            db.add(Room(key=r['key'], title=r['title'], color=r['color']))
    db.commit()

@app.on_event('startup')
def startup_event():
    db = next(get_db())
    seed_rooms(db)
    allowed = os.getenv('ALLOWED_TELEGRAM_IDS','')
    dev = os.getenv('DEVELOPER_TELEGRAM_ID','')
    if allowed:
        for tid in [t.strip() for t in allowed.split(',') if t.strip()]:
            if not db.query(User).filter(User.telegram_id==tid).first():
                db.add(User(telegram_id=tid, name='', role='user'))
    if dev:
        if not db.query(User).filter(User.telegram_id==dev).first():
            db.add(User(telegram_id=dev, name='', role='developer'))
    db.commit()

def overlaps(a_start, a_end, b_start, b_end):
    return (a_start < b_end) and (b_start < a_end)

@app.post('/api/verify_init')
async def verify_init(payload: dict, db: Session = Depends(get_db)):
    # payload must contain telegram_id (from client) and optionally init_data (server can verify)
    telegram_id = str(payload.get('telegram_id',''))
    if not telegram_id:
        raise HTTPException(status_code=400, detail='telegram_id required')
    user = db.query(User).filter(User.telegram_id==telegram_id).first()
    if not user:
        raise HTTPException(status_code=403, detail='Доступ запрещён')
    return {'ok': True, 'role': user.role}

@app.post('/api/book')
async def create_booking(b: BookingCreate, request: Request, db: Session = Depends(get_db)):
    # basic validations
    start = datetime.strptime(b.start_time, '%H:%M').time()
    end = datetime.strptime(b.end_time, '%H:%M').time()
    if end <= start:
        raise HTTPException(status_code=400, detail='Время окончания должно быть позже времени начала')
    # rooms
    rooms = db.query(Room).filter(Room.key.in_(b.room_keys)).all()
    if not rooms:
        raise HTTPException(status_code=400, detail='Неверные комнаты')
    # check overlaps for same date
    for room in rooms:
        existing = db.query(Booking).filter(Booking.date==b.date).all()
        for ex in existing:
            if room in ex.rooms:
                ex_s = datetime.strptime(ex.start_time,'%H:%M').time()
                ex_e = datetime.strptime(ex.end_time,'%H:%M').time()
                if overlaps(start,end,ex_s,ex_e):
                    raise HTTPException(status_code=400, detail=f"Комната '{room.title}' уже занята в указанное время")
    # create booking(s)
    created = []
    def make_booking_for(d):
        bk = Booking(
            date=d,
            start_time=b.start_time,
            end_time=b.end_time,
            organizer_name=b.organizer_name,
            purpose=b.purpose,
            notes=b.notes,
            created_by=str(b.organizer_name),
            recur_weekly=bool(b.recur_weekly),
            recur_end_date=b.recur_end_date
        )
        bk.rooms = rooms
        db.add(bk)
        db.commit()
        db.refresh(bk)
        created.append(bk)

    make_booking_for(b.date)
    if b.recur_weekly and b.recur_end_date:
        cur = b.date + timedelta(days=7)
        while cur <= b.recur_end_date:
            # check overlaps for each occurrence
            conflict = False
            for room in rooms:
                for ex in db.query(Booking).filter(Booking.date==cur).all():
                    if room in ex.rooms:
                        ex_s = datetime.strptime(ex.start_time,'%H:%M').time()
                        ex_e = datetime.strptime(ex.end_time,'%H:%M').time()
                        if overlaps(start,end,ex_s,ex_e):
                            conflict = True
                            break
                if conflict: break
            if conflict:
                # skip this occurrence
                cur = cur + timedelta(days=7)
                continue
            make_booking_for(cur)
            cur = cur + timedelta(days=7)

    out = []
    for bk in created:
        out.append({
            'id': bk.id,
            'date': bk.date.isoformat(),
            'start_time': bk.start_time,
            'end_time': bk.end_time,
            'rooms': [r.title for r in bk.rooms],
            'organizer_name': bk.organizer_name,
            'purpose': bk.purpose,
            'notes': bk.notes
        })
    return JSONResponse({'created': out})

@app.get('/api/bookings')
async def get_bookings(year: int = None, month: int = None, day: int = None, db: Session = Depends(get_db)):
    q = db.query(Booking)
    if year and month and day:
        d = date(year,month,day)
        q = q.filter(Booking.date==d)
    elif year and month:
        start = date(year,month,1)
        if month==12:
            end = date(year+1,1,1)
        else:
            end = date(year,month+1,1)
        q = q.filter(Booking.date >= start).filter(Booking.date < end)
    else:
        q = q.filter(Booking.date >= date.today())
    res = []
    for b in q.all():
        res.append({
            'id': b.id,
            'date': b.date.isoformat(),
            'start_time': b.start_time,
            'end_time': b.end_time,
            'rooms': [r.title for r in b.rooms],
            'room_keys': [r.key for r in b.rooms],
            'organizer_name': b.organizer_name,
            'purpose': b.purpose,
            'notes': b.notes
        })
    return JSONResponse(res)
