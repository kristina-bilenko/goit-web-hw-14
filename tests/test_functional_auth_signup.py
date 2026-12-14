from unittest.mock import MagicMock


def test_create_user(client, user, monkeypatch):
    mock_send_email = MagicMock()
    monkeypatch.setattr("routers.auth.send_email", mock_send_email)

    mock_gravatar = MagicMock()
    mock_gravatar.return_value.get_image.return_value = None
    monkeypatch.setattr("repository.users.Gravatar", mock_gravatar)

    response = client.post("/api/auth/signup", json=user)

    assert response.status_code == 201, response.text

    data = response.json()
    assert data["user"]["email"] == user["email"]
    assert data["user"]["username"] == user["username"]
    assert "id" in data["user"]


def test_repeat_create_user(client, user, monkeypatch):
    mock_send_email = MagicMock()
    monkeypatch.setattr("routers.auth.send_email", mock_send_email)

    mock_gravatar = MagicMock()
    mock_gravatar.return_value.get_image.return_value = None
    monkeypatch.setattr("repository.users.Gravatar", mock_gravatar)

    client.post("/api/auth/signup", json=user)

    response = client.post("/api/auth/signup", json=user)

    assert response.status_code == 409, response.text

    data = response.json()
    assert data["detail"] == "Account already exists"
