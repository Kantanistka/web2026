from fastapi.testclient import TestClient


def test_crud_and_boundary_scenarios(client: TestClient) -> None:
    #1 изначально список пуст (200)
    resp_empty = client.get("/users")
    assert resp_empty.status_code == 200
    assert resp_empty.json() == []

    #2 создание администратора (201)
    resp_admin = client.post(
        "/users",
        json={
            "name": "Alexey",
            "email": "admin@example.com",
            "age": 25,
            "role": "admin",
        },
    )
    assert resp_admin.status_code == 201
    admin_data = resp_admin.json()
    assert admin_data["id"] == 1
    assert admin_data["role"] == "admin"

    #3 граничные значения возраста: 14 и 120 (201)
    resp_min_age = client.post(
        "/users",
        json={
            "name": "YoungUser",
            "email": "young@example.com",
            "age": 14,
            "role": "user",
        },
    )
    assert resp_min_age.status_code == 201
    assert resp_min_age.json()["age"] == 14

    resp_max_age = client.post(
        "/users",
        json={
            "name": "SeniorUser",
            "email": "senior@example.com",
            "age": 120,
            "role": "moderator",
        },
    )
    assert resp_max_age.status_code == 201
    assert resp_max_age.json()["age"] == 120

    #4 получение пользователя по ID (200)
    resp_get = client.get("/users/2")
    assert resp_get.status_code == 200
    assert resp_get.json()["email"] == "young@example.com"

    #5 обновление пользователя (200)
    resp_put = client.put(
        "/users/2",
        json={
            "name": "YoungUpdated",
            "email": "young@example.com",
            "age": 15,
            "role": "user",
        },
    )
    assert resp_put.status_code == 200
    assert resp_put.json()["name"] == "YoungUpdated"
    assert resp_put.json()["age"] == 15

    #6 удаление обычного пользователя (204)
    resp_del = client.delete("/users/2")
    assert resp_del.status_code == 204


def test_validation_business_rules_and_error_codes(client: TestClient) -> None:
    client.post(
        "/users",
        json={
            "name": "OnlyAdmin",
            "email": "onlyadmin@example.com",
            "age": 30,
            "role": "admin",
        },
    )

    #граничная ошибка валидации: возраст 13 (422)
    resp_age_13 = client.post(
        "/users",
        json={
            "name": "TooYoung",
            "email": "tooyoung@example.com",
            "age": 13,
            "role": "user",
        },
    )
    assert resp_age_13.status_code == 422
    assert resp_age_13.json()["error"]["code"] == "VALIDATION_ERROR"

    #граничная ошибка валидации: возраст 121 (422)
    resp_age_121 = client.post(
        "/users",
        json={
            "name": "TooOld",
            "email": "tooold@example.com",
            "age": 121,
            "role": "user",
        },
    )
    assert resp_age_121.status_code == 422

    #бизнес-правило: дубликат email (409)
    resp_dup = client.post(
        "/users",
        json={
            "name": "Clone",
            "email": "onlyadmin@example.com",
            "age": 22,
            "role": "user",
        },
    )
    assert resp_dup.status_code == 409
    assert resp_dup.json()["error"]["code"] == "BUSINESS_RULE_CONFLICT"

    #некорректный ID (400) и несуществующий ID (404)
    resp_bad_id = client.get("/users/-3")
    assert resp_bad_id.status_code == 400
    assert resp_bad_id.json()["error"]["code"] == "BAD_REQUEST"

    resp_not_found = client.get("/users/999")
    assert resp_not_found.status_code == 404
    assert resp_not_found.json()["error"]["code"] == "NOT_FOUND"

    #бизнес-правило: нельзя удалить единственного админа (409)
    resp_del_admin = client.delete("/users/1")
    assert resp_del_admin.status_code == 409
    assert resp_del_admin.json()["error"]["code"] == "BUSINESS_RULE_CONFLICT"

    #обработка серверной ошибки (500)
    resp_500 = client.get("/debug/error-500")
    assert resp_500.status_code == 500
    assert resp_500.json()["error"]["code"] == "INTERNAL_SERVER_ERROR"