import os
import tempfile

import pytest

# Configure the app before it is imported: in-memory DB, no email, fixed key.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["REPLICATION_MODE"] = "true"
os.environ["MAIL_USERNAME"] = ""
os.environ["MAIL_PASSWORD"] = ""
os.chdir(tempfile.mkdtemp())  # app.py creates ./temp in the working directory

from app import app as flask_app  # noqa: E402
from extensions import db  # noqa: E402
from models import (  # noqa: E402
    ANNOTATOR_ROLE,
    DEVELOPER_ROLE,
    CSVFile,
    CSVFileInvite,
    Review,
    User,
)


@pytest.fixture()
def app():
    flask_app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    with flask_app.app_context():
        db.drop_all()
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def make_user(name, role):
    user = User(name=name, email=f"{name}@example.test", role=role, is_verified=True)
    user.set_password("password123")
    db.session.add(user)
    db.session.commit()
    return user


def make_file(owner, n_reviews=3):
    csv_file = CSVFile(filename=f"{owner.name}.csv", uploaded_by=owner.id)
    db.session.add(csv_file)
    db.session.flush()
    for i in range(n_reviews):
        db.session.add(Review(text=f"review {i} of {owner.name}", csv_file_id=csv_file.id))
    db.session.commit()
    return csv_file


def invite(csv_file, user):
    db.session.add(CSVFileInvite(csv_file_id=csv_file.id, user_id=user.id))
    db.session.commit()


def login_as(client, user):
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user.id)
        sess["_fresh"] = True


@pytest.fixture()
def world(app):
    """Two developers with one file each; two annotators, one invited to A's file."""
    dev_a = make_user("deva", DEVELOPER_ROLE)
    dev_b = make_user("devb", DEVELOPER_ROLE)
    ann_in = make_user("annin", ANNOTATOR_ROLE)
    ann_out = make_user("annout", ANNOTATOR_ROLE)
    file_a = make_file(dev_a)
    file_b = make_file(dev_b)
    invite(file_a, ann_in)
    return dict(dev_a=dev_a, dev_b=dev_b, ann_in=ann_in, ann_out=ann_out,
                file_a=file_a, file_b=file_b)
