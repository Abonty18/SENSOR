"""Preprocessing, model annotation, scraper limit and demo accounts."""
import datetime as dt
import types

import pytest

import routes
from conftest import login_as, make_file, make_user
from extensions import db
from models import ANNOTATOR_ROLE, DEVELOPER_ROLE, Annotation, CSVFile, CSVFileInvite, Review, User


def _nltk_ready():
    from text_preprocessing import missing_nltk_data
    return not missing_nltk_data()


needs_nltk = pytest.mark.skipif(not _nltk_ready(), reason="NLTK data not installed")

# (Review, Processed) pairs taken verbatim from the Zenodo test_1594.csv
DATASET_PAIRS = [
    ("have not been able sign back since . family overseas. this their primary communication japan. "
     "the verification too strict. course, today world, not have the same phone from years ago!",
     "not able sign back since family overseas primary communication japan verification strict course "
     "today world not phone year ago"),
    ("not know what has happened instagram and meta system. but you are absolutely disgusting. you let people "
     "stay online who share murderous videos,steal other people identities and share hatred, yet you cancel and "
     "delete people accounts who have done nothing wrong and then there way get touch. shame you. angry",
     "not know happen instagram meta system absolutely disgust let people stay online share murderous video "
     "steal people identity share hatred yet cancel delete people account do nothing wrong way get touch shame angry"),
]


@needs_nltk
@pytest.mark.parametrize("review,processed", DATASET_PAIRS)
def test_prepare_reproduces_dataset_processing(review, processed):
    from text_preprocessing import prepare
    assert prepare(review) == processed


@needs_nltk
def test_prepare_cleans_raw_text():
    from text_preprocessing import prepare
    out = prepare("I DON'T want @bob to see my location!!! https://x.com 123")
    assert "@" not in out and "http" not in out and "123" not in out
    assert "not" in out and "location" in out  # negation is kept, words lemmatised/lower-cased
    assert prepare(None) == ""


def test_model_annotation_uses_loader_and_labels(world, client, monkeypatch):
    import model_loader
    seen = {}

    def fake_predict(texts):
        seen["texts"] = texts
        return [0, 1, 2][: len(texts)]

    monkeypatch.setattr(model_loader, "model", object())
    monkeypatch.setattr(model_loader, "predict_labels", fake_predict)
    login_as(client, world["dev_a"])

    resp = client.post(f"/model_annotation/{world['file_a'].id}")
    assert resp.status_code == 200
    assert seen["texts"] == [r.text for r in Review.query.filter_by(csv_file_id=world["file_a"].id)]
    labels = sorted(a.annotation for a in Annotation.query.filter_by(status="model"))
    assert labels == sorted(model_loader.LABELS.values())

    summary = client.get(f"/model_annotation_summary/{world['file_a'].id}").get_json()
    assert summary["total"] == len(labels)
    assert summary["model_name"] == model_loader.MODEL_NAME
    assert "Google Play" in summary["model_note"]


def test_model_annotation_reports_missing_model(world, client, monkeypatch):
    import model_loader
    monkeypatch.setattr(model_loader, "model", None)
    login_as(client, world["dev_a"])
    assert client.post(f"/model_annotation/{world['file_a'].id}").status_code == 500


def _fake_store(n, start=dt.datetime(2025, 6, 30)):
    """n distinct reviews, one per hour going back in time, served 100 at a time."""
    items = [{"at": start - dt.timedelta(hours=i), "content": f"review number {i}", "score": 5} for i in range(n)]

    def fake_reviews(app_id, lang, country, sort, count, continuation_token=None):
        pos = continuation_token or 0
        batch = items[pos:pos + count]
        return batch, (pos + count if pos + count < len(items) else None)
    return fake_reviews


def test_scraper_respects_max_count(monkeypatch):
    monkeypatch.setattr(routes, "reviews", _fake_store(3000))
    df = routes.fetch_reviews_by_date("com.example", dt.date(2025, 1, 1), dt.date(2025, 12, 31), max_count=1234)
    assert len(df) == 1234
    assert list(df.columns) == ["score", "content", "date"]  # no reviewer names


def test_scraper_stops_at_start_date(monkeypatch):
    monkeypatch.setattr(routes, "reviews", _fake_store(500))  # covers about 21 days
    df = routes.fetch_reviews_by_date("com.example", dt.date(2025, 6, 25), dt.date(2025, 6, 30), max_count=5000)
    assert len(df) > 0
    assert df["date"].min() >= "2025-06-25"


def test_scrape_form_rejects_too_many(world, client, monkeypatch):
    monkeypatch.setattr(routes, "reviews", _fake_store(10))
    login_as(client, world["dev_a"])
    resp = client.post("/scrape_reviews", data={"app_id": "com.example", "start_date": "2025-01-01",
                                                "end_date": "2025-12-31", "count": "9000"})
    assert resp.status_code == 302  # back to home with an error, no CSV
    resp = client.post("/scrape_reviews", data={"app_id": "com.example", "start_date": "2025-01-01",
                                                "end_date": "2025-12-31", "count": "5"})
    assert resp.status_code == 200 and resp.headers["Content-Type"].startswith("text/csv")
    assert resp.data.decode().count("review number") == 5


def test_seed_demo_creates_and_resets(app):
    from demo import DEMO_FILE, seed_demo
    dev, annotators = seed_demo("demo-pass-123")
    assert dev.role == DEVELOPER_ROLE and dev.is_verified and dev.check_password("demo-pass-123")
    assert all(a.role == ANNOTATOR_ROLE for a in annotators)
    f = CSVFile.query.filter_by(uploaded_by=dev.id, filename=DEMO_FILE).one()
    assert Review.query.filter_by(csv_file_id=f.id).count() == 20
    assert {i.user_id for i in CSVFileInvite.query.filter_by(csv_file_id=f.id)} == {a.id for a in annotators}

    # running again is harmless; reset removes what visitors did
    seed_demo("demo-pass-123")
    assert CSVFile.query.filter_by(uploaded_by=dev.id).count() == 1
    extra = make_file(dev)
    review = Review.query.filter_by(csv_file_id=f.id).first()
    db.session.add(Annotation(review_id=review.id, user_id=annotators[0].id, annotation="Privacy-irrelevant"))
    db.session.commit()

    seed_demo("demo-pass-123", reset=True)
    assert CSVFile.query.filter_by(uploaded_by=dev.id).count() == 1
    assert db.session.get(CSVFile, extra.id) is None
    assert Annotation.query.count() == 0
    assert User.query.filter(User.email.like("demo-%")).count() == 3
