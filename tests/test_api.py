def test_health(client):
    data = client.get("/v1/health").get_json()
    assert data["status"] == "ok" and data["rows"] == 20


def test_cities_lists_all_with_counts(client):
    items = client.get("/v1/cities").get_json()["items"]
    by_id = {c["id"]: c for c in items}
    assert by_id["baku"]["days"] == 10 and by_id["shaki"]["days"] == 0
    assert by_id["baku"]["name"] == "Bakı"


def test_weather_pagination(client):
    page1 = client.get("/v1/weather?city=baku&per_page=4&page=1").get_json()
    page3 = client.get("/v1/weather?city=baku&per_page=4&page=3").get_json()
    assert page1["total"] == 10 and len(page1["items"]) == 4
    assert len(page3["items"]) == 2


def test_weather_filters_by_date_range(client):
    data = client.get("/v1/weather?city=ganja&start=2026-12-03&end=2026-12-05").get_json()
    assert [i["date"] for i in data["items"]] == ["2026-12-03", "2026-12-04", "2026-12-05"]


def test_bad_inputs_return_400(client):
    assert client.get("/v1/weather?start=2026-13-45").status_code == 400
    assert client.get("/v1/weather?per_page=1000").status_code == 400
    assert client.get("/v1/weather?page=abc").status_code == 400
    assert client.get("/v1/weather?start=2026-12-09&end=2026-12-01").status_code == 400


def test_unknown_city_returns_404_and_injection_is_harmless(client):
    assert client.get("/v1/weather?city=paris").status_code == 404
    assert client.get("/v1/weather?city=baku' OR '1'='1").status_code == 404
    assert client.get("/v1/weather/paris/summary").status_code == 404


def test_summary_values(client):
    s = client.get("/v1/weather/baku/summary").get_json()
    assert s["days"] == 10
    assert s["avg_temp_max_c"] == 15.5
    assert s["total_precip_mm"] == 15.0
    assert s["rainy_days"] == 5
    assert s["hottest_day"] == {"date": "2026-12-10", "temp_max_c": 20.0}


def test_summary_without_data_is_404(client):
    assert client.get("/v1/weather/baku/summary?start=2030-01-01").status_code == 404


def test_post_not_allowed(client):
    resp = client.post("/v1/weather")
    assert resp.status_code == 405 and "error" in resp.get_json()
