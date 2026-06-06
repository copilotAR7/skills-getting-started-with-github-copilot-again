import copy
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

client = TestClient(app)
original_activities = copy.deepcopy(activities)

@pytest.fixture(autouse=True)
def reset_activities():
    activities.clear()
    activities.update(copy.deepcopy(original_activities))
    yield
    activities.clear()
    activities.update(copy.deepcopy(original_activities))


def signup_url(activity_name: str) -> str:
    return f"/activities/{quote(activity_name)}/signup"


def remove_participant_url(activity_name: str, email: str) -> str:
    return f"/activities/{quote(activity_name)}/participants/{quote(email)}"


def test_get_activities_returns_all_activities():
    # Arrange
    expected_activity = "Chess Club"

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)
    assert expected_activity in payload
    assert payload[expected_activity]["max_participants"] == 12


def test_signup_for_activity_adds_participant():
    # Arrange
    activity_name = "Chess Club"
    email = "student1@mergington.edu"
    assert email not in activities[activity_name]["participants"]

    # Act
    response = client.post(signup_url(activity_name), params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for {activity_name}"
    assert email in activities[activity_name]["participants"]


def test_signup_for_activity_rejects_duplicate_signup():
    # Arrange
    activity_name = "Chess Club"
    email = activities[activity_name]["participants"][0]

    # Act
    response = client.post(signup_url(activity_name), params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_remove_participant_removes_existing_participant():
    # Arrange
    activity_name = "Programming Class"
    email = "temp_student@mergington.edu"
    activities[activity_name]["participants"].append(email)
    assert email in activities[activity_name]["participants"]

    # Act
    response = client.delete(remove_participant_url(activity_name, email))

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Removed {email} from {activity_name}"
    assert email not in activities[activity_name]["participants"]


def test_remove_participant_returns_404_for_unknown_participant():
    # Arrange
    activity_name = "Programming Class"
    email = "unknown_student@mergington.edu"

    # Act
    response = client.delete(remove_participant_url(activity_name, email))

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"
