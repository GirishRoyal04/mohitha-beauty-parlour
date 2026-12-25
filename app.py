import logging
import sys
from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, send_from_directory
from werkzeug.middleware.proxy_fix import ProxyFix

from config import Config, INSTANCE_DIR
from extensions import db, csrf


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Set SECRET_KEY")
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    app.logger.setLevel(logging.INFO)
    if not app.logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(
            "%(asctime)s %(levelname)s %(name)s: %(message)s"
        ))
        app.logger.addHandler(handler)
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    csrf.init_app(app)

    with app.app_context():
        from models import Appointment, Branch, Course, Gallery, Promotion, Service, Staff
        from seed import seed

        db.create_all()
        seed()

    @app.get("/")
    def index():
        from models import Branch, Course, Gallery, Promotion, Service, Staff

        services = Service.query.filter_by(active=True).order_by(Service.category_id, Service.name).all()
        courses = Course.query.filter_by(active=True).order_by(Course.title).all()
        gallery = Gallery.query.order_by(Gallery.id.desc()).limit(6).all()
        promotions = Promotion.query.filter_by(active=True).order_by(Promotion.id.desc()).all()
        branches = Branch.query.all()
        staff = Staff.query.filter_by(active=True).all()
        return render_template(
            "index.html",
            services=services,
            courses=courses,
            gallery=gallery,
            promotions=promotions,
            branches=branches,
            staff=staff,
        )

    @app.post("/book")
    def book():
        from models import Service, Staff
        from booking import book as create_booking

        try:
            service = db.session.get(Service, int(request.form["service_id"]))
            staff = db.session.get(Staff, int(request.form["staff_id"]))
            day = datetime.strptime(request.form["date"], "%Y-%m-%d").date()
            hour, minute = (int(v) for v in request.form["time"].split(":"))
            start = hour * 60 + minute
        except (KeyError, TypeError, ValueError):
            flash("Please complete all booking fields.", "error")
            return redirect("/#booking")

        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        if not service or not staff:
            flash("Please select a valid service and stylist.", "error")
            return redirect("/#booking")
        if not name or not phone or not email:
            flash("Name, phone, and email are required to book.", "error")
            return redirect("/#booking")
        if len(name) > 100 or len(phone) > 20 or len(email) > 120:
            flash("Please check the length of your contact details.", "error")
            return redirect("/#booking")

        appointment = create_booking(
            service,
            staff,
            day,
            start,
            name=name,
            phone=phone,
            email=email,
            notes=request.form.get("notes", "").strip(),
        )
        if appointment is None:
            flash("That slot is unavailable. Please choose another time.", "error")
        else:
            flash(f"Appointment request received! Booking reference: #{appointment.id}", "success")
        return redirect("/#booking")

    @app.get("/api/availability")
    def availability():
        from models import Service, Staff
        from booking import available_slots

        try:
            service = db.session.get(Service, int(request.args["service_id"]))
            staff = db.session.get(Staff, int(request.args["staff_id"]))
            day = datetime.strptime(request.args["date"], "%Y-%m-%d").date()
        except (KeyError, TypeError, ValueError):
            return {"slots": []}, 400
        if not service or not staff:
            return {"slots": []}, 404
        slots = available_slots(service, staff, day)
        return {
            "slots": [
                f"{minutes // 60:02d}:{minutes % 60:02d}"
                for minutes in slots
            ]
        }

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=False)