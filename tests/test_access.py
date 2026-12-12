import pytest

from conftest import login_as
from models import Annotation, Review

FR = "Privacy-Related Feature Request"


@pytest.mark.parametrize("method,path", [
    ("get", "/track_progress/{id}"),
    ("get", "/download_annotated_csv/{id}"),
    ("get", "/download_model_annotations/{id}"),
    ("get", "/model_annotation_summary/{id}"),
    ("get", "/review_feedback/{id}"),
    ("get", "/start_annotation/{id}"),
    ("post", "/model_annotation/{id}"),
])
def test_developer_cannot_reach_another_developers_file(app, world, method, path):
    client = app.test_client()
    login_as(client, world["dev_b"])
    resp = getattr(client, method)(path.format(id=world["file_a"].id))
    assert resp.status_code == 404


def test_developer_file_list_shows_only_own_files(app, world):
    client = app.test_client()
    login_as(client, world["dev_b"])
    page = client.get("/csv_files").get_data(as_text=True)
    assert "devb.csv" in page
    assert "deva.csv" not in page


def test_uninvited_annotator_cannot_open_file(app, world):
    client = app.test_client()
    login_as(client, world["ann_out"])
    resp = client.get(f"/annotate_csv/{world['file_a'].id}")
    assert resp.status_code == 302
    assert Review.query.filter_by(in_progress_by=world["ann_out"].id).count() == 0


def _submit(client, review, label=FR):
    return client.post("/submit_annotation", data={
        "review_id": review.id, "csv_file_id": review.csv_file_id, "annotation": label,
    })


def test_uninvited_annotator_cannot_submit(app, world):
    client = app.test_client()
    login_as(client, world["ann_out"])
    review = Review.query.filter_by(csv_file_id=world["file_a"].id).first()
    _submit(client, review)
    assert Annotation.query.count() == 0


def test_invited_annotator_submits_once(app, world):
    client = app.test_client()
    login_as(client, world["ann_in"])
    review = Review.query.filter_by(csv_file_id=world["file_a"].id).first()

    _submit(client, review)
    _submit(client, review)  # second attempt on the same review

    assert Annotation.query.filter_by(review_id=review.id).count() == 1
    assert Review.query.get(review.id).annotation_count == 1


def test_unknown_label_is_rejected(app, world):
    client = app.test_client()
    login_as(client, world["ann_in"])
    review = Review.query.filter_by(csv_file_id=world["file_a"].id).first()
    _submit(client, review, label="anything")
    assert Annotation.query.count() == 0


def test_developer_cannot_submit_human_annotation(app, world):
    client = app.test_client()
    login_as(client, world["dev_a"])
    review = Review.query.filter_by(csv_file_id=world["file_a"].id).first()
    _submit(client, review)
    assert Annotation.query.count() == 0
