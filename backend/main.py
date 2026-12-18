import os
import random
from pathlib import Path
from typing import Optional

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from database import get_conn, init_db

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"
ASSETS_DIR = FRONTEND_DIR / "assets"

load_dotenv(BASE_DIR / ".env")
init_db()

app = FastAPI(title="Tripora Travel Agency API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class TripPlanRequest(BaseModel):
    destination: str = Field(..., min_length=2)
    start_date: str
    days: int = Field(default=5, ge=1, le=21)
    travelers: int = Field(default=2, ge=1, le=20)
    style: str = "Balanced"


class BudgetRequest(BaseModel):
    days: int = Field(..., ge=1, le=30)
    travelers: int = Field(..., ge=1, le=20)
    stay_per_night: int = Field(..., ge=0)
    food_per_day: int = Field(..., ge=0)
    transport_per_day: int = Field(..., ge=0)
    activities_total: int = Field(default=0, ge=0)


class BookingRequest(BaseModel):
    item_name: str
    travel_dates: str
    lead_name: str
    contact_info: str
    travelers: int = Field(..., ge=1, le=20)
    special_requests: Optional[str] = ""
    unit_price_inr: int = Field(..., ge=0)


class ChatbotRequest(BaseModel):
    query: str = Field(..., min_length=2)


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=2)
    email: str = Field(..., min_length=5)
    message: str = Field(..., min_length=5)


@app.get("/api/destinations")
def list_destinations():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM destinations").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/api/destinations/{destination_id}")
def get_destination(destination_id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM destinations WHERE id = ?", (destination_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Destination not found")
    return dict(row)


@app.get("/api/packages")
def list_packages():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM packages").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/api/packages/{package_id}")
def get_package(package_id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM packages WHERE id = ?", (package_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Package not found")
    return dict(row)


@app.get("/api/hotels")
def list_hotels(destination: Optional[str] = Query(default=None)):
    conn = get_conn()
    if destination:
        rows = conn.execute(
            "SELECT * FROM hotels WHERE LOWER(destination) LIKE ?",
            (f"%{destination.lower()}%",),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM hotels").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/trip-planner")
def create_trip_plan(req: TripPlanRequest):
    itinerary = []
    for day in range(1, req.days + 1):
        if day == 1:
            activity = f"Arrival in {req.destination}, hotel check-in & local sunset walk."
        elif day == req.days:
            activity = f"Leisure breakfast, souvenir shopping & departure from {req.destination}."
        else:
            activity = f"Guided {req.style.lower()} exploration: top sights, local food trail & evening relaxation."
        itinerary.append({"day": f"Day {day}", "plan": activity})

    return {
        "destination": req.destination,
        "start_date": req.start_date,
        "days": req.days,
        "travelers": req.travelers,
        "itinerary": itinerary,
    }


@app.post("/api/budget")
def calculate_budget(req: BudgetRequest):
    stay = req.days * req.stay_per_night
    food = req.days * req.food_per_day * req.travelers
    transport = req.days * req.transport_per_day
    total = stay + food + transport + req.activities_total
    return {
        "stay_total": stay,
        "food_total": food,
        "transport_total": transport,
        "activities_total": req.activities_total,
        "estimated_total_inr": total,
    }


@app.post("/api/bookings")
def create_booking(req: BookingRequest):
    ref = f"TRP-2026-{random.randint(1000, 9999)}"
    total = req.unit_price_inr * req.travelers
    conn = get_conn()
    conn.execute(
        """INSERT INTO bookings
           (booking_reference, item_name, travel_dates, lead_name, contact_info, travelers, special_requests, total_inr)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (ref, req.item_name, req.travel_dates, req.lead_name, req.contact_info, req.travelers, req.special_requests, total),
    )
    conn.commit()
    conn.close()
    return {
        "booking_reference": ref,
        "item_name": req.item_name,
        "travel_dates": req.travel_dates,
        "lead_name": req.lead_name,
        "travelers": req.travelers,
        "total_inr": total,
        "status": "Request Recorded",
    }


@app.get("/api/bookings/{booking_reference}")
def lookup_booking(booking_reference: str, contact: Optional[str] = Query(default=None)):
    conn = get_conn()
    if contact:
        row = conn.execute(
            "SELECT * FROM bookings WHERE UPPER(booking_reference) = ? AND LOWER(contact_info) = ?",
            (booking_reference.upper(), contact.lower()),
        ).fetchone()
    else:
        row = conn.execute(
            "SELECT * FROM bookings WHERE UPPER(booking_reference) = ?",
            (booking_reference.upper(),),
        ).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Booking reference not found")
    return dict(row)


@app.post("/api/chatbot")
async def chatbot_query(req: ChatbotRequest):
    api_key = os.getenv("TAVILY_API_KEY", "").strip()
    if api_key and api_key != "your_tavily_api_key_here":
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    "https://api.tavily.com/search",
                    json={
                        "api_key": api_key,
                        "query": f"travel guide {req.query}",
                        "search_depth": "basic",
                        "max_results": 3,
                        "include_answer": True,
                    },
                )
                data = resp.json()
                answer = data.get("answer") or ""
                if not answer and data.get("results"):
                    answer = data["results"][0].get("content", "")[:320]
                if answer:
                    return {"reply": answer, "source": "tavily"}
        except Exception:
            pass

    q = req.query.lower()
    if "maldives" in q:
        reply = "Maldives-ku Nov to Apr best season! Coral Cove Villas-la stay + reef snorkeling romba super-ah irukkum. Booking section-la request podalam."
    elif "bali" in q:
        reply = "Bali-ku Ubud Rice Terraces, Uluwatu Temple & Tanah Lot must-visit. Apr to Oct best time to visit."
    elif "budget" in q:
        reply = "Namma Budget Calculator-la stay, food, transport & activities enter pannina udane total estimate ₹ la varum!"
    else:
        reply = f"'{req.query}' pathi nalla idea! Andaman Island Escape (₹28,500), Goa Coastal Retreat (₹16,500), aprm Himachal Alpine Trail (₹24,900) namma top packages. Booking section-la details check pannunga."
    return {"reply": reply, "source": "tripora-assistant"}


@app.post("/api/contact")
def submit_contact(req: ContactRequest):
    conn = get_conn()
    conn.execute(
        "INSERT INTO contact_enquiries (name, email, message) VALUES (?, ?, ?)",
        (req.name, req.email, req.message),
    )
    conn.commit()
    conn.close()
    return {"message": "Unga enquiry save aayiduchu! Namma team seekiram contact pannuvanga."}


if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
