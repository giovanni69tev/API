from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()

rooms: list[dict] = []
bookings: list[dict] = []

class Room(BaseModel):
    name: str
    capacity: int
    room_type: str

@app.get("/")
def root():
    return JSONResponse(
        content={"message": "Привет, это моя система бронирования!"},
        media_type="application/json; charset=utf-8"
    )

@app.get("/rooms")
def get_rooms():
    return JSONResponse(content=rooms, media_type="application/json; charset=utf-8")

@app.post("/rooms")
def create_room(room: Room):
    new_room = {
        "id": len(rooms) + 1,
        "name": room.name,
        "capacity": room.capacity,
        "room_type": room.room_type
    }
    rooms.append(new_room)
    return JSONResponse(content=new_room, media_type="application/json; charset=utf-8")

class Booking(BaseModel):
    room_id: int
    date: str
    time_from: str
    time_to: str
    booked_by: str

@app.post("/bookings")
def create_booking(booking: Booking):
    room=next((room for room in rooms if room["id"] == booking.room_id), None)
    if not room:
        raise HTTPException(status_code=404, detail="Аудитория не найдена")
    
    for b in bookings:
        if b["room_id"] == booking.room_id and b["date"] == booking.date:
            if (booking.time_from < b["time_to"] and booking.time_to > b["time_from"]):
                raise HTTPException(status_code=400, detail="Аудитория уже забронирована в это время")
    new_booking = {
        "id": len(bookings) + 1,
        "room_id": booking.room_id,
        "date": booking.date,
        "time_from": booking.time_from,
        "time_to": booking.time_to,
        "booked_by": booking.booked_by
    }
    bookings.append(new_booking)
    return JSONResponse(content=new_booking, media_type="application/json; charset=utf-8")

@app.get("/bookings")
def get_bookings():
    return JSONResponse(content=bookings, media_type="application/json; charset=utf-8")

@app.get("/room/{room_id}/bookings")
def get_room_bookings(room_id: int):
    room = next ((room for room in rooms if room["id"] == room_id), None)
    if not room:
        raise HTTPException(status_code=404, detail="Аудитория не найдена")
    room_bookings = [b for b in bookings if b["room_id"] == room_id]
    return JSONResponse(content=room_bookings, media_type="application/json; charset=utf-8")

@app.get("/rooms/free")
def get_free_rooms(date: str, time_from: str, time_to: str):
    free_rooms = []
    for room in rooms:
        busy = False
        for booking in bookings:
            if booking["room_id"] == room["id"] and booking["date"] == date:
                if (time_from < booking["time_to"] and time_to > booking["time_from"]):
                    busy = True
                    break
        if not busy:
            free_rooms.append(room)
    return JSONResponse(content=free_rooms, media_type="application/json; charset=utf-8")

@app.delete("/bookings/{booking_id}")
def delete_booking(booking_id: int):
    for i, booking in enumerate(bookings):
        if booking["id"] == booking_id:
            bookings.pop(i)
            return JSONResponse(content={"message": "Бронирование удалено"}, media_type="application/json; charset=utf-8")
        
    raise HTTPException(status_code=404, detail="Бронирование не найдено")