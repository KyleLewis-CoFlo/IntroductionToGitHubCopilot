from fastapi.testclient import TestClient
from src.app import app


client = TestClient(app)


def test_get_activities():
    resp = client.get('/activities')
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    # Expect at least one known activity
    assert 'Chess Club' in data


def test_signup_and_unregister_cycle():
    activity = 'Chess Club'
    test_email = 'test_student@example.com'

    # Ensure email is not already registered
    resp = client.get('/activities')
    assert resp.status_code == 200
    participants = resp.json()[activity]['participants']
    if test_email in participants:
        # remove if left from prior run
        resp = client.post(f"/activities/{activity}/unregister?email={test_email}")
        assert resp.status_code == 200

    # Sign up
    resp = client.post(f"/activities/{activity}/signup?email={test_email}")
    assert resp.status_code == 200
    assert 'Signed up' in resp.json().get('message', '')

    # Verify participant present
    resp = client.get('/activities')
    assert resp.status_code == 200
    participants = resp.json()[activity]['participants']
    assert test_email in participants

    # Unregister
    resp = client.post(f"/activities/{activity}/unregister?email={test_email}")
    assert resp.status_code == 200
    assert 'Unregistered' in resp.json().get('message', '')

    # Verify removed
    resp = client.get('/activities')
    assert resp.status_code == 200
    participants = resp.json()[activity]['participants']
    assert test_email not in participants
