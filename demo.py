"""Demo accounts so reviewers can try SENSOR without signing up.

    flask --app app seed-demo            # create the accounts and sample file once
    flask --app app seed-demo --reset    # also wipe what visitors did with them

Creates one Developer and two Annotators (verified, password from the
DEMO_PASSWORD environment variable) and a file of 20 sample reviews owned by
the Developer with both Annotators invited.
"""
import csv
import os

import click
from flask.cli import with_appcontext

from extensions import db
from models import (ANNOTATOR_ROLE, DEVELOPER_ROLE, Annotation, CompletedReview, CSVFile, CSVFileInvite,
                    DeveloperFeedback, Review, User)

DEMO_USERS = [
    ("Demo Developer", "demo-developer@example.com", DEVELOPER_ROLE),
    ("Demo Annotator 1", "demo-annotator1@example.com", ANNOTATOR_ROLE),
    ("Demo Annotator 2", "demo-annotator2@example.com", ANNOTATOR_ROLE),
]
DEMO_FILE = "demo_sample_reviews.csv"
SAMPLE_CSV = os.path.join(os.path.dirname(__file__), "examples", "sample_reviews.csv")


def _wipe_files_of(user):
    for f in CSVFile.query.filter_by(uploaded_by=user.id).all():
        review_ids = [r.id for r in Review.query.filter_by(csv_file_id=f.id)]
        if review_ids:
            ann_ids = [a.id for a in Annotation.query.filter(Annotation.review_id.in_(review_ids))]
            if ann_ids:
                DeveloperFeedback.query.filter(DeveloperFeedback.annotation_id.in_(ann_ids)).delete(synchronize_session=False)
                Annotation.query.filter(Annotation.id.in_(ann_ids)).delete(synchronize_session=False)
            Review.query.filter(Review.id.in_(review_ids)).delete(synchronize_session=False)
        CompletedReview.query.filter_by(csv_file_id=f.id).delete(synchronize_session=False)
        CSVFileInvite.query.filter_by(csv_file_id=f.id).delete(synchronize_session=False)
        db.session.delete(f)


def seed_demo(password, reset=False):
    users = {}
    for name, email, role in DEMO_USERS:
        u = User.query.filter_by(email=email).first()
        if u is None:
            u = User(name=name, email=email, role=role)
            db.session.add(u)
        u.role, u.is_verified = role, True
        u.set_password(password)
        users[role if role == DEVELOPER_ROLE else email] = u
    db.session.flush()

    dev = users[DEVELOPER_ROLE]
    annotators = [users[e] for _, e, r in DEMO_USERS if r == ANNOTATOR_ROLE]
    if reset:
        _wipe_files_of(dev)  # only the demo developer's files; other users' data is never touched
        db.session.flush()
        db.session.expire_all()  # bulk deletes bypass the session's identity map

    if CSVFile.query.filter_by(uploaded_by=dev.id, filename=DEMO_FILE).first() is None:
        with open(SAMPLE_CSV, newline="", encoding="utf-8") as fh:
            texts = [row["content"] for row in csv.DictReader(fh) if row.get("content")]
        f = CSVFile(filename=DEMO_FILE, uploaded_by=dev.id)
        db.session.add(f)
        db.session.flush()
        db.session.add_all(Review(text=t, csv_file_id=f.id) for t in texts)
        db.session.add_all(CSVFileInvite(csv_file_id=f.id, user_id=a.id) for a in annotators)
    db.session.commit()
    return dev, annotators


@click.command("seed-demo")
@click.option("--reset", is_flag=True, help="Delete everything the demo accounts did, then re-create the sample file.")
@with_appcontext
def seed_demo_command(reset):
    password = os.environ.get("DEMO_PASSWORD", "")
    if len(password) < 8:
        raise click.UsageError("Set DEMO_PASSWORD (at least 8 characters) in the environment.")
    seed_demo(password, reset=reset)
    click.echo("Demo accounts ready: " + ", ".join(e for _, e, _ in DEMO_USERS))
