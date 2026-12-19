import argparse
import sys

import requests

BASE = "http://127.0.0.1:5000"


def get(path, params=None):
    resp = requests.get(BASE + path, params=params, timeout=10)
    if resp.status_code != 200:
        sys.exit(f"Xeta {resp.status_code}: {resp.json().get('error')}")
    return resp.json()


def all_pages(city, start, end):
    # butun sehifeleri generatorla oxuyur
    page = 1
    while True:
        data = get("/v1/weather", {"city": city, "start": start, "end": end, "page": page, "per_page": 20})
        yield from data["items"]
        if page * data["per_page"] >= data["total"]:
            return
        page += 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--city", default="baku")
    parser.add_argument("--start")
    parser.add_argument("--end")
    args = parser.parse_args()

    rows = list(all_pages(args.city, args.start, args.end))
    print(f"{'tarix':<12}{'max C':>7}{'min C':>7}{'yagis mm':>10}")
    for r in rows:
        print(f"{r['date']:<12}{r['temp_max_c']:>7}{r['temp_min_c']:>7}{r['precip_mm']:>10}")
    s = get(f"/v1/weather/{args.city}/summary", {"start": args.start, "end": args.end})
    print(f"\n{s['name']}: {s['days']} gun, orta max {s['avg_temp_max_c']} C, orta min {s['avg_temp_min_c']} C, "
          f"cemi yagis {s['total_precip_mm']} mm, yagisli gun {s['rainy_days']}")
    print("En isti gun:", s["hottest_day"]["date"], s["hottest_day"]["temp_max_c"], "C")


if __name__ == "__main__":
    main()
