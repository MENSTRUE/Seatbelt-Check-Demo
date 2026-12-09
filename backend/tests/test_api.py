from conftest import make_png


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["model_loaded"] is True


def test_model_info_matches_reports(client):
    r = client.get("/api/model")
    assert r.status_code == 200
    body = r.json()
    assert body["classes"] == {"0": "seatbelt", "1": "no_seatbelt"}
    assert body["input_shape"] == [1, 3, 640, 640]
    assert body["sha256_matches_report"] is True
    assert body["test_metrics"]["split"] == "test"


def test_predict_real_image(client, sample_image_bytes):
    r = client.post("/api/predict", files={"file": ("cabin.jpg", sample_image_bytes, "image/jpeg")})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["verdict"] in {"seatbelt", "no_seatbelt", "inconclusive"}
    w, h = body["image"]["width"], body["image"]["height"]
    for d in body["detections"]:
        assert d["class_name"] in {"seatbelt", "no_seatbelt"}
        assert 0.25 <= d["confidence"] <= 1
        b = d["box"]
        assert 0 <= b["x1"] <= b["x2"] <= w and 0 <= b["y1"] <= b["y2"] <= h


def test_threshold_monotonic(client, sample_image_bytes):
    f = {"file": ("cabin.jpg", sample_image_bytes, "image/jpeg")}
    low = client.post("/api/predict?conf=0.05", files=f).json()["detections"]
    high = client.post("/api/predict?conf=0.9", files=f).json()["detections"]
    assert len(high) <= len(low)


def test_blank_image_is_handled(client):
    r = client.post("/api/predict", files={"file": ("blank.png", make_png(), "image/png")})
    assert r.status_code == 200
    assert r.json()["verdict"] in {"inconclusive", "seatbelt", "no_seatbelt"}


def test_rejects_wrong_type(client):
    r = client.post("/api/predict", files={"file": ("a.txt", b"hello", "text/plain")})
    assert r.status_code == 415


def test_rejects_corrupt_image(client):
    r = client.post("/api/predict", files={"file": ("bad.jpg", b"\xff\xd8\xff not really", "image/jpeg")})
    assert r.status_code == 400


def test_rejects_empty(client):
    r = client.post("/api/predict", files={"file": ("e.jpg", b"", "image/jpeg")})
    assert r.status_code == 400


def test_rejects_bad_threshold(client, sample_image_bytes):
    r = client.post("/api/predict?conf=2", files={"file": ("c.jpg", sample_image_bytes, "image/jpeg")})
    assert r.status_code == 422
