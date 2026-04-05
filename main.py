from fastapi import FastAPI, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse  # এই লাইনটি যোগ করা হয়েছে
from sqlalchemy.orm import Session
import easyocr
import cv2
import numpy as np
import os

from database import engine, Base, get_db
from models import Vehicle

# অটোমেটিক টেবিল তৈরি করবে
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# AI Reader লোড করা (একবারই লোড হবে)
reader = easyocr.Reader(['en'])

# ডাটাবেসের ডাটা দেখানোর জন্য একটি হোম পেজ (View Page)
@app.get("/", response_class=HTMLResponse)
def home_view(db: Session = Depends(get_db)):
    vehicles = db.query(Vehicle).order_by(Vehicle.entry_time.desc()).all()
    
    # সিম্পল এবং ক্লিন ডিজাইন (CSS সহ)
    html_content = """
    <html>
        <head>
            <title>Car Tracking Dashboard</title>
            <style>
                body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background-color: #f4f7f6; }
                h2 { color: #2c3e50; text-align: center; }
                table { width: 100%; border-collapse: collapse; background: white; box-shadow: 0 5px 15px rgba(0,0,0,0.1); border-radius: 8px; overflow: hidden; }
                th, td { padding: 15px; text-align: left; border-bottom: 1px solid #eee; }
                th { background-color: #3498db; color: white; text-transform: uppercase; letter-spacing: 1px; }
                tr:hover { background-color: #f9f9f9; }
                .status-success { color: #27ae60; font-weight: bold; }
            </style>
        </head>
        <body>
            <h2>🚗 Vehicle Entry Logs (AI Detection)</h2>
            <table>
                <tr>
                    <th>ID</th>
                    <th>Plate Number</th>
                    <th>Location</th>
                    <th>Entry Time</th>
                </tr>
    """
    
    for v in vehicles:
        html_content += f"""
                <tr>
                    <td>{v.id}</td>
                    <td><strong>{v.plate_number}</strong></td>
                    <td>{v.location}</td>
                    <td>{v.entry_time.strftime('%Y-%m-%d %H:%M:%S')}</td>
                </tr>
        """
    
    if not vehicles:
        html_content += "<tr><td colspan='4' style='text-align:center;'>No data found in database.</td></tr>"

    html_content += "</table></body></html>"
    return html_content

@app.post("/upload-plate/")
async def upload_plate(location: str = "Main Gate", file: UploadFile = File(...), db: Session = Depends(get_db)):
    # ১. ছবি সেভ করা
    if not os.path.exists("static/uploads"):
        os.makedirs("static/uploads")
        
    file_path = f"static/uploads/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # ২. AI দিয়ে নাম্বার পড়া
    image = cv2.imread(file_path)
    results = reader.readtext(image)
    plate_text = " ".join([res[1] for res in results]).upper()

    # ৩. ডাটাবেসে সেভ করা
    new_vehicle = Vehicle(plate_number=plate_text, location=location, image_path=file_path)
    db.add(new_vehicle)
    db.commit()
    db.refresh(new_vehicle)

    return {"plate": plate_text, "status": "Success"}

@app.get("/vehicles/")
def get_vehicles(db: Session = Depends(get_db)):
    return db.query(Vehicle).all()