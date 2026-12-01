import pytest
import requests

import api_client


class FakeStreamlit:
    def __init__(self, session_state):
        self.session_state = session_state
        self.rerun_count = 0

    def rerun(self):
        self.rerun_count += 1


def unauthorized_response():
    response = requests.Response()
    response.status_code = 401
    response.url = "http://test"
    response._content = b'{"detail":"Invalid email or password"}'
    response.headers["Content-Type"] = "application/json"
    return response


@pytest.mark.parametrize(
    "path",
    [
        "/auth/login",
        "/auth/register",
        "/auth/forgot-password",
        "/auth/reset-password",
    ],
)
def test_public_auth_401_does_not_expire_session(monkeypatch, path):
    fake_streamlit = FakeStreamlit({})
    monkeypatch.setattr(api_client, "st", fake_streamlit)
    monkeypatch.setattr(
        api_client.requests,
        "request",
        lambda *args, **kwargs: unauthorized_response(),
    )

    with pytest.raises(requests.HTTPError):
        api_client.request("POST", path, json={})

    assert fake_streamlit.rerun_count == 0
    assert "session_expired_notice" not in fake_streamlit.session_state


def test_protected_401_still_expires_session(monkeypatch):
    fake_streamlit = FakeStreamlit(
        {"access_token": "expired-token", "user": (1, "user", "user@example.com", False)}
    )
    monkeypatch.setattr(api_client, "st", fake_streamlit)
    monkeypatch.setattr(
        api_client.requests,
        "request",
        lambda *args, **kwargs: unauthorized_response(),
    )

    with pytest.raises(requests.HTTPError):
        api_client.request("GET", "/conversations")

    assert fake_streamlit.rerun_count == 1
    assert "access_token" not in fake_streamlit.session_state
    assert "user" not in fake_streamlit.session_state
    assert fake_streamlit.session_state["session_expired_notice"] is True
