import pytest

from app import create_app
from extensions import db
from models import Appointment, Service, Staff


@pytest.fixture
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SECRET_KEY": "test-key",
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}",
        "UPLOAD_FOLDER": tmp_path / "uploads",
    })
    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_homepage_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Mohitha Beauty Parlour" in response.data
    assert b"Reserve your visit" in response.data


def test_availability_requires_valid_options(client):
    response = client.get("/api/availability")
    assert response.status_code == 400
    assert response.get_json() == {"slots": []}


def test_booking_saves_appointment(client, app):
    with app.app_context():
        service = Service.query.first()
        staff = Staff.query.first()
        service_id, staff_id = service.id, staff.id

    response = client.get(
        "/api/availability",
        query_string={
            "service_id": service_id,
            "staff_id": staff_id,
            "date": "2099-01-01",
        },
    )
    assert response.status_code == 200
    time = response.get_json()["slots"][0]

    response = client.post("/book", data={
        "service_id": service_id,
        "staff_id": staff_id,
        "date": "2099-01-01",
        "time": time,
        "name": "Test Customer",
        "phone": "9999999999",
        "email": "customer@example.com",
    })
    assert response.status_code == 302
    with app.app_context():
        appointment = db.session.scalar(db.select(Appointment))
        assert appointment is not None
        assert appointment.name == "Test Customer"
        assert appointment.email == "customer@example.com"


def test_booking_requires_email(client, app):
    with app.app_context():
        service = Service.query.first()
        staff = Staff.query.first()
        service_id, staff_id = service.id, staff.id

    response = client.post("/book", data={
        "service_id": service_id,
        "staff_id": staff_id,
        "date": "2099-01-01",
        "time": "09:00",
        "name": "Test Customer",
        "phone": "9999999999",
    })
    assert response.status_code == 302
    with app.app_context():
        assert db.session.scalar(db.select(Appointment)) is None


def test_not_found_page_renders(client):
    response = client.get("/missing-page")
    assert response.status_code == 404
    assert b"Page not found" in response.data
