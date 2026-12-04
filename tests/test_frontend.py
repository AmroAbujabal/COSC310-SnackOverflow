from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_frontend_is_served_with_its_script_and_stylesheet():
    page = client.get("/")
    script = client.get("/app.js")
    stylesheet = client.get("/index.css")

    assert page.status_code == 200
    assert "SnackOverflow" in page.text
    assert "Search by name, cuisine, address, or rating" in page.text
    assert 'rel="stylesheet"' in page.text
    assert 'href="index.css"' in page.text
    assert script.status_code == 200
    assert "loadRestaurants" in script.text
    assert "images.unsplash.com" not in script.text
    assert stylesheet.status_code == 200
    assert "text/css" in stylesheet.headers["content-type"]
    assert "body" in stylesheet.text


def test_management_frontend_is_served_with_its_script_and_stylesheet():
    page = client.get("/management")
    script = client.get("/management.js")
    stylesheet = client.get("/index.css")

    assert page.status_code == 200
    assert "Management front end" in page.text
    assert 'id="restaurant-form"' in page.text
    assert 'id="menu-form"' in page.text
    assert 'id="reports-management"' in page.text
    assert 'id="revenue-report-rows"' in page.text
    assert 'id="order-count-report-rows"' in page.text
    assert 'id="popular-items-report-rows"' in page.text
    assert 'rel="stylesheet"' in page.text
    assert 'href="index.css"' in page.text
    assert script.status_code == 200
    assert 'method: "PATCH"' in script.text
    assert 'requestJson("/customers/me")' in script.text
    assert 'user.role !== "admin"' in script.text
    assert '"/reports/revenue-by-restaurant"' in script.text
    assert '"/reports/order-counts-by-status"' in script.text
    assert '"/reports/most-ordered-items"' in script.text
    assert stylesheet.status_code == 200
    assert "text/css" in stylesheet.headers["content-type"]
    assert "body" in stylesheet.text
