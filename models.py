"""Times are stored as minutes after midnight (540 = 09:00), in India time."""
from datetime import datetime, timezone
from werkzeug.security import check_password_hash, generate_password_hash
from extensions import db

C, I, S, T, B = db.Column, db.Integer, db.String, db.Text, db.Boolean


def now():
    return datetime.now(timezone.utc)


def FK(target, **kw):
    kw.setdefault("nullable", False)
    return C(I, db.ForeignKey(target), index=True, **kw)


class Base(db.Model):
    __abstract__ = True
    id = C(I, primary_key=True)


class Account(Base):
    __abstract__ = True
    email = C(S(120), unique=True, nullable=False)
    password_hash = C(S(256), nullable=False)

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)


class User(Account):
    __tablename__ = "users"
    name = C(S(100), nullable=False)
    phone = C(S(20), nullable=False)
    created_at = C(db.DateTime, default=now)


class Admin(Account):
    __tablename__ = "admins"


class Category(Base):
    __tablename__ = "categories"
    name = C(S(80), unique=True, nullable=False)


class Service(Base):
    __tablename__ = "services"
    category_id = FK("categories.id")
    name = C(S(100), unique=True, nullable=False)
    description = C(T, default="")
    price = C(I, nullable=False)
    duration = C(I, nullable=False)
    image = C(S(255))
    featured = C(B, default=False)
    active = C(B, default=True)
    category = db.relationship("Category", backref="services")
    __table_args__ = (db.CheckConstraint("price >= 0 AND duration > 0"),)


class Branch(Base):
    __tablename__ = "branches"
    name = C(S(100), unique=True, nullable=False)
    address = C(T, default="")
    phone = C(S(20))


staff_services = db.Table(
    "staff_services",
    C("staff_id", db.ForeignKey("staff.id"), primary_key=True),
    C("service_id", db.ForeignKey("services.id"), primary_key=True),
)


class Staff(Base):
    __tablename__ = "staff"
    branch_id = FK("branches.id")
    name = C(S(100), nullable=False)
    active = C(B, default=True)
    services = db.relationship("Service", secondary=staff_services, backref="staff")
    branch = db.relationship("Branch", backref="staff")


class Hours(Base):
    __abstract__ = True
    weekday = C(I, nullable=False)  # 0 = Monday
    start = C(I, nullable=False)
    end = C(I, nullable=False)


class BusinessHours(Hours):
    __tablename__ = "business_hours"
    branch_id = FK("branches.id")
    break_start = C(I)
    break_end = C(I)
    __table_args__ = (db.UniqueConstraint("branch_id", "weekday"),)


class StaffAvailability(Hours):
    __tablename__ = "staff_availability"
    staff_id = FK("staff.id")
    __table_args__ = (db.UniqueConstraint("staff_id", "weekday"),)


class Holiday(Base):
    __tablename__ = "holidays"
    branch_id = FK("branches.id")
    day = C(db.Date, nullable=False)
    reason = C(S(120))
    __table_args__ = (db.UniqueConstraint("branch_id", "day"),)


class Appointment(Base):
    __tablename__ = "appointments"
    user_id = FK("users.id", nullable=True)
    service_id = FK("services.id")
    staff_id = FK("staff.id")
    branch_id = FK("branches.id")
    day = C(db.Date, nullable=False, index=True)
    start = C(I, nullable=False)
    duration = C(I, nullable=False)
    price = C(I, nullable=False)
    name = C(S(100), nullable=False)
    phone = C(S(20), nullable=False)
    email = C(S(120), nullable=False)
    notes = C(T, default="")
    status = C(S(20), default="pending", index=True)
    created_at = C(db.DateTime, default=now)
    blocks = db.relationship("SlotBlock", cascade="all, delete-orphan")


class SlotBlock(Base):
    """One row per 15 minutes booked. The unique rule stops overlaps."""
    __tablename__ = "slot_blocks"
    appointment_id = FK("appointments.id")
    staff_id = FK("staff.id")
    day = C(db.Date, nullable=False)
    minute = C(I, nullable=False)
    __table_args__ = (db.UniqueConstraint("staff_id", "day", "minute"),)


class Course(Base):
    __tablename__ = "courses"
    title = C(S(120), unique=True, nullable=False)
    description = C(T, default="")
    duration = C(S(50))
    fee = C(I, nullable=False)
    syllabus = C(T, default="")
    eligibility = C(T, default="")
    benefits = C(T, default="")
    image = C(S(255))
    active = C(B, default=True)


class CourseEnrollment(Base):
    __tablename__ = "course_enrollments"
    course_id = FK("courses.id")
    user_id = FK("users.id", nullable=True)
    name = C(S(100), nullable=False)
    phone = C(S(20), nullable=False)
    email = C(S(120), nullable=False)
    status = C(S(20), default="new")
    created_at = C(db.DateTime, default=now)
    __table_args__ = (db.UniqueConstraint("course_id", "email"),)


class Review(Base):
    __tablename__ = "reviews"
    user_id = FK("users.id")
    rating = C(I, nullable=False)
    comment = C(T, nullable=False)
    approved = C(B, default=False, index=True)
    __table_args__ = (db.CheckConstraint("rating BETWEEN 1 AND 5"),)


class Gallery(Base):
    __tablename__ = "gallery"
    title = C(S(120))
    category = C(S(60), index=True)
    image = C(S(255), nullable=False)


class Promotion(Base):
    __tablename__ = "promotions"
    title = C(S(120), nullable=False)
    description = C(T)
    starts = C(db.Date)
    ends = C(db.Date)
    active = C(B, default=True)
