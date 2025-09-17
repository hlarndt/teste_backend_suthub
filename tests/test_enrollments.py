from .conftest import auth

def test_enrollment_happy_path(client):
    client.post("/age-groups", json={"min_age": 10, "max_age": 20}, auth=auth())
    res = client.post("/enrollments", json={"name": "Heinrich Arndt", "age": 15, "cpf": "12345678900"}, auth=auth())
    assert res.status_code == 202
    res = client.get("/enrollments/12345678900", auth=auth())
    assert res.status_code == 200 and res.json()["status"] == "APPROVED"

def test_enrollment_rejected_when_no_group(client):
    res = client.post("/enrollments", json={"name": "No Group", "age": 99, "cpf": "99999999999"}, auth=auth())
    assert res.status_code == 202
    res = client.get("/enrollments/99999999999", auth=auth())
    assert res.status_code == 200 and res.json()["status"] == "REJECTED"
