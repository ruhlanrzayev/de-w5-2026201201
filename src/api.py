import datetime as dt

from flask import Flask, jsonify, request

import config
from db import connect

FIELDS = "city, date, temp_max_c, temp_min_c, precip_mm, wind_max_kmh"


class BadRequest(Exception):
    pass


def parse_date(name):
    value = request.args.get(name)
    if value is None:
        return None
    try:
        return dt.date.fromisoformat(value).isoformat()
    except ValueError:
        raise BadRequest(f"{name} YYYY-MM-DD formatinda olmalidir: {value!r}")


def parse_int(name, default, low, high):
    raw = request.args.get(name)
    if raw is None:
        return default
    try:
        number = int(raw)
    except ValueError:
        raise BadRequest(f"{name} tam ededdir: {raw!r}")
    if not low <= number <= high:
        raise BadRequest(f"{name} {low} ile {high} arasinda olmalidir")
    return number


def date_range():
    start, end = parse_date("start"), parse_date("end")
    if start and end and start > end:
        raise BadRequest("start end-den boyuk ola bilmez")
    return start, end


def city_or_404(slug):
    slug = slug.lower()
    if slug not in config.CITIES:
        return None
    return slug


def create_app(db_path=None):
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.json.sort_keys = False

    def db():
        return connect(db_path)

    def row(r):
        return {
            "city": r["city"],
            "date": r["date"],
            "temp_max_c": r["temp_max_c"],
            "temp_min_c": r["temp_min_c"],
            "precip_mm": r["precip_mm"],
            "wind_max_kmh": r["wind_max_kmh"],
        }

    @app.errorhandler(BadRequest)
    def bad_request(err):
        return jsonify(error=str(err)), 400

    @app.errorhandler(404)
    def not_found(_):
        return jsonify(error="Tapilmadi"), 404

    @app.errorhandler(405)
    def not_allowed(_):
        return jsonify(error="Bu metod desteklenmir (yalniz GET)"), 405

    @app.get("/")
    def index():
        return jsonify(
            name="Azerbaycan hava API-si",
            source="Open-Meteo (open-meteo.com)",
            endpoints=[
                "GET /v1/health",
                "GET /v1/cities",
                "GET /v1/weather?city=&start=&end=&page=&per_page=",
                "GET /v1/weather/<city>/summary?start=&end=",
            ],
        )

    @app.get("/v1/health")
    def health():
        with db() as conn:
            n, last = conn.execute("SELECT COUNT(*), MAX(fetched_at) FROM daily_weather").fetchone()
        return jsonify(status="ok", rows=n, last_ingest=last)

    @app.get("/v1/cities")
    def cities():
        with db() as conn:
            counts = {
                r["city"]: (r["n"], r["first"], r["last"])
                for r in conn.execute("SELECT city, COUNT(*) n, MIN(date) first, MAX(date) last FROM daily_weather GROUP BY city")
            }
        items = []
        for slug, (name, lat, lon) in config.CITIES.items():
            n, first, last = counts.get(slug, (0, None, None))
            items.append({"id": slug, "name": name, "lat": lat, "lon": lon, "days": n, "first_date": first, "last_date": last})
        return jsonify(items=items)

    @app.get("/v1/weather")
    def weather():
        start, end = date_range()
        page = parse_int("page", 1, 1, 100000)
        per_page = parse_int("per_page", 20, 1, 100)
        city = request.args.get("city")
        if city is not None:
            city = city_or_404(city)
            if city is None:
                return jsonify(error=f"Namelum seher: {request.args['city']!r}", valid=list(config.CITIES)), 404
        where, args = ["1 = 1"], []
        if city:
            where.append("city = ?")
            args.append(city)
        if start:
            where.append("date >= ?")
            args.append(start)
        if end:
            where.append("date <= ?")
            args.append(end)
        clause = " AND ".join(where)
        with db() as conn:
            total = conn.execute(f"SELECT COUNT(*) FROM daily_weather WHERE {clause}", args).fetchone()[0]
            rows = conn.execute(
                f"SELECT {FIELDS} FROM daily_weather WHERE {clause} ORDER BY date, city LIMIT ? OFFSET ?",
                args + [per_page, (page - 1) * per_page],
            ).fetchall()
        return jsonify(page=page, per_page=per_page, total=total, items=[row(r) for r in rows])

    @app.get("/v1/weather/<slug>/summary")
    def summary(slug):
        city = city_or_404(slug)
        if city is None:
            return jsonify(error=f"Namelum seher: {slug!r}", valid=list(config.CITIES)), 404
        start, end = date_range()
        where, args = ["city = ?"], [city]
        if start:
            where.append("date >= ?")
            args.append(start)
        if end:
            where.append("date <= ?")
            args.append(end)
        clause = " AND ".join(where)
        with db() as conn:
            agg = conn.execute(
                f"SELECT COUNT(*) days, ROUND(AVG(temp_max_c), 2) avg_max, ROUND(AVG(temp_min_c), 2) avg_min, "
                f"ROUND(SUM(precip_mm), 2) total_precip, SUM(precip_mm > 1) rainy_days "
                f"FROM daily_weather WHERE {clause}",
                args,
            ).fetchone()
            hottest = conn.execute(
                f"SELECT date, temp_max_c FROM daily_weather WHERE {clause} AND temp_max_c IS NOT NULL "
                f"ORDER BY temp_max_c DESC, date LIMIT 1",
                args,
            ).fetchone()
            coldest = conn.execute(
                f"SELECT date, temp_min_c FROM daily_weather WHERE {clause} AND temp_min_c IS NOT NULL "
                f"ORDER BY temp_min_c, date LIMIT 1",
                args,
            ).fetchone()
        if agg["days"] == 0:
            return jsonify(error="Bu araliqda data yoxdur"), 404
        return jsonify(
            city=city,
            name=config.CITIES[city][0],
            days=agg["days"],
            avg_temp_max_c=agg["avg_max"],
            avg_temp_min_c=agg["avg_min"],
            total_precip_mm=agg["total_precip"],
            rainy_days=agg["rainy_days"],
            hottest_day={"date": hottest["date"], "temp_max_c": hottest["temp_max_c"]} if hottest else None,
            coldest_day={"date": coldest["date"], "temp_min_c": coldest["temp_min_c"]} if coldest else None,
        )

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
