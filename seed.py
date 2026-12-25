"""Sample data. All prices, fees, durations and hours are placeholders to edit."""
import os
from extensions import db
from models import *

SERVICES = {  # name: (price INR, minutes)
 "Facial": {"Basic Facial":(500,45),"Gold Facial":(1200,60),"Diamond Facial":(1800,75),"Fruit Facial":(800,60),"Cleanup":(400,30),"Skin Care Treatments":(1500,60)},
 "Eyebrow and Face": {"Eyebrow Threading":(50,15),"Upper Lip Threading":(30,15),"Forehead Threading":(40,15),"Face Threading":(200,30)},
 "Hair": {"Hair Cut":(250,30),"Layer Hair Cut":(450,45),"Hair Styling":(600,45),"Hair Spa":(900,60),"Hair Wash":(200,30),"Hair Coloring":(1500,90),"Hair Straightening":(3500,180),"Hair Treatment":(1200,60)},
 "Hand and Foot": {"Manicure":(400,45),"Pedicure":(500,45),"Luxury Manicure":(700,60),"Luxury Pedicure":(900,60)},
 "Makeup": {"Bridal Makeup":(12000,180),"Engagement Makeup":(7000,120),"Party Makeup":(2500,90),"Reception Makeup":(8000,120),"Professional Makeup":(3000,90)},
}
COURSES = ["Professional Makeup","Bridal Makeup","Basic Beautician","Advanced Beautician","Hair Styling","Hair Cutting","Facial Training","Manicure and Pedicure Training","Complete Beauty Parlour Training"]


def seed():
    if Category.query.first():
        return
    for cat, items in SERVICES.items():
        c = Category(name=cat)
        db.session.add_all([Service(category=c, name=n, price=p, duration=d, description=f"{n} at Mohitha Beauty Parlour.") for n, (p, d) in items.items()])
    db.session.add_all([Course(title=t if "Training" in t else f"{t} Course", fee=10000, duration="To be confirmed") for t in COURSES])
    branch = Branch(name="Main Branch", phone="+919885085322")
    staff = Staff(name="Stylist 1", branch=branch, services=Service.query.all())
    db.session.add(staff)
    db.session.flush()
    for wd in range(7):
        db.session.add(BusinessHours(branch_id=branch.id, weekday=wd, start=540, end=1140, break_start=780, break_end=840))
        db.session.add(StaffAvailability(staff_id=staff.id, weekday=wd, start=540, end=1140))
    email, password = os.getenv("ADMIN_EMAIL"), os.getenv("ADMIN_PASSWORD")
    if email and password:
        admin = Admin(email=email.lower())
        admin.set_password(password)
        db.session.add(admin)
    db.session.commit()
