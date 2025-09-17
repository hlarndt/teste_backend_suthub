from .conftest import auth

def test_create_and_list_age_groups(client):
    res = client.post("/age-groups", json={"min_age": 18, "max_age": 25}, auth=auth())
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["min_age"] == 18 and body["max_age"] == 25
    res = client.get("/age-groups", auth=auth())
    assert res.status_code == 200
    items = res.json()
    assert any(i["min_age"] == 18 and i["max_age"] == 25 for i in items)
