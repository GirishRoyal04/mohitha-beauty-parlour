from datetime import datetime, timedelta, timezone
from sqlalchemy.exc import IntegrityError
from extensions import db
from models import *

IST = timezone(timedelta(hours=5, minutes=30))
STEP = 15


def available_slots(service, staff, day, interval=30):
    today = datetime.now(IST)
    if (
        not service
        or not staff
        or day < today.date()
        or not (service.active and staff.active)
        or service not in staff.services
    ):
        return []
    if Holiday.query.filter_by(branch_id=staff.branch_id, day=day).first():
        return []
    shop = BusinessHours.query.filter_by(branch_id=staff.branch_id, weekday=day.weekday()).first()
    work = StaffAvailability.query.filter_by(staff_id=staff.id, weekday=day.weekday()).first()
    if not shop or not work:
        return []
    taken = {b.minute for b in SlotBlock.query.filter_by(staff_id=staff.id, day=day)}
    earliest = today.hour * 60 + today.minute if day == today.date() else -1
    slots = []
    for t in range(max(shop.start, work.start), min(shop.end, work.end) - service.duration + 1, interval):
        end = t + service.duration
        in_break = shop.break_start is not None and t < shop.break_end and end > shop.break_start
        if t > earliest and not in_break and not taken.intersection(range(t, end, STEP)):
            slots.append(t)
    return slots


def book(service, staff, day, start, **customer):
    """Returns the appointment, or None if the slot is no longer free."""
    if not service or not staff:
        return None
    if start not in available_slots(service, staff, day):
        return None
    appt = Appointment(service_id=service.id, staff_id=staff.id, branch_id=staff.branch_id,
                       day=day, start=start, duration=service.duration, price=service.price, **customer)
    appt.blocks = [SlotBlock(staff_id=staff.id, day=day, minute=m)
                   for m in range(start, start + service.duration, STEP)]
    db.session.add(appt)
    try:
        db.session.commit()
    except IntegrityError:  # someone else booked it a moment earlier
        db.session.rollback()
        return None
    return appt


def cancel(appt):
    appt.status = "cancelled"
    appt.blocks.clear()  # frees the slot
    db.session.commit()
