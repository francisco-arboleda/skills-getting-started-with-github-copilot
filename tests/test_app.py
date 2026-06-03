from copy import deepcopy

from fastapi.testclient import TestClient

from src.app import app, activities

client = TestClient(app)


def test_get_activities_returns_activities():
    # Arrange
    expected_activity_name = "Chess Club"

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert expected_activity_name in data
    assert "description" in data[expected_activity_name]
    assert "participants" in data[expected_activity_name]


def test_signup_for_activity_adds_participant():
    # Arrange
    original_activities = deepcopy(activities)
    new_email = "teststudent@mergington.edu"
    activity_name = "Chess Club"
    signup_url = f"/activities/{activity_name}/signup?email={new_email}"

    try:
        # Act
        response = client.post(signup_url)

        # Assert
        assert response.status_code == 200
        assert response.json()["message"] == f"Signed up {new_email} for {activity_name}"
        assert new_email in activities[activity_name]["participants"]
    finally:
        activities.clear()
        activities.update(original_activities)


def test_duplicate_signup_returns_400():
    # Arrange
    original_activities = deepcopy(activities)
    existing_email = activities["Chess Club"]["participants"][0]
    activity_name = "Chess Club"
    signup_url = f"/activities/{activity_name}/signup?email={existing_email}"

    try:
        # Act
        response = client.post(signup_url)

        # Assert
        assert response.status_code == 400
        assert response.json()["detail"] == "Student is already signed up for this activity"
    finally:
        activities.clear()
        activities.update(original_activities)


def test_unregister_from_activity_removes_participant():
    # Arrange
    original_activities = deepcopy(activities)
    activity_name = "Chess Club"
    email_to_unregister = "michael@mergington.edu"
    unregister_url = f"/activities/{activity_name}/unregister?email={email_to_unregister}"

    try:
        assert email_to_unregister in activities[activity_name]["participants"]

        # Act
        response = client.post(unregister_url)

        # Assert
        assert response.status_code == 200
        assert response.json()["message"] == f"Unregistered {email_to_unregister} from {activity_name}"
        assert email_to_unregister not in activities[activity_name]["participants"]
    finally:
        activities.clear()
        activities.update(original_activities)


def test_unregister_nonexistent_participant_returns_400():
    # Arrange
    original_activities = deepcopy(activities)
    activity_name = "Chess Club"
    missing_email = "missingstudent@mergington.edu"
    unregister_url = f"/activities/{activity_name}/unregister?email={missing_email}"

    try:
        # Act
        response = client.post(unregister_url)

        # Assert
        assert response.status_code == 400
        assert response.json()["detail"] == "Student is not registered for this activity"
    finally:
        activities.clear()
        activities.update(original_activities)
