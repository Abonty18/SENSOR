import pytest

import routes
from models import User


@pytest.fixture()
def otp_app(app, monkeypatch):
    app.config["REPLICATION_MODE"] = False
    sent = {}
    monkeypatch.setattr(routes, "send_otp_email", lambda email, otp: sent.update(email=email, otp=otp))
    yield app, sent
    app.config["REPLICATION_MODE"] = True


def register(client, email="new@example.com"):
    return client.post("/register", data={
        "name": "New User", "email": email, "password": "password123",
        "confirm_password": "password123", "role": "Annotator",
    })


def test_otp_is_not_stored_in_the_session(otp_app):
    app, sent = otp_app
    client = app.test_client()
    register(client)
    assert sent.get("otp")
    with client.session_transaction() as sess:
        assert "otp" not in sess
        assert sent["otp"] not in str(dict(sess))


def test_correct_code_creates_verified_user(otp_app):
    app, sent = otp_app
    client = app.test_client()
    register(client)
    client.post("/verify_otp", data={"otp": sent["otp"]})
    user = User.query.filter_by(email="new@example.com").first()
    assert user is not None and user.is_verified


def test_wrong_codes_are_limited(otp_app):
    app, sent = otp_app
    client = app.test_client()
    register(client)
    wrong = "000000" if sent["otp"] != "000000" else "111111"
    for _ in range(routes.OTP_MAX_ATTEMPTS):
        client.post("/verify_otp", data={"otp": wrong})
    # Even the right code no longer works after too many wrong ones
    client.post("/verify_otp", data={"otp": sent["otp"]})
    assert User.query.filter_by(email="new@example.com").first() is None


def test_expired_code_is_refused(otp_app):
    app, sent = otp_app
    client = app.test_client()
    register(client)
    with client.session_transaction() as sess:
        sess["otp_expiry"] = 0
    client.post("/verify_otp", data={"otp": sent["otp"]})
    assert User.query.filter_by(email="new@example.com").first() is None
