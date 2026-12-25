import pytest

from app import create_app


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


def test_not_found_page_renders(client):
    response = client.get("/missing-page")
    assert response.status_code == 404
    assert b"Page not found" in response.data
