"""Compute the metrics of Table II from the raw outputs (mean and 95% CI over seeds 1-10).

Usage (from the repository root): python scripts/analyse.py
"""
import json
import math
import os
import re
import statistics as st

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "raw")
SOFIA = {"-14007697#0", "-14007697#1", "1366357372", "14007697#0", "14007697#1", "23189001"} | {f"345361603#{i}" for i in range(6)}


def items(path, tag):
    text = open(path, encoding="utf-8").read()
    return [dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))) for m in re.finditer(r"<%s ([^>]*)/?>" % tag, text)]


def metrics(scen, seed):
    stops = items(os.path.join(RAW, f"{scen}_s{seed}_stop.xml"), "stopinfo")
    trips = items(os.path.join(RAW, f"{scen}_s{seed}_trip.xml"), "tripinfo")
    text = open(os.path.join(RAW, f"{scen}_s{seed}_person.xml"), encoding="utf-8").read()
    persons = re.findall(r'<personinfo id="(pax[^"]*)"[^>]*>(.*?)</personinfo>', text, re.S)
    vr = open(os.path.join(RAW, f"{scen}_s{seed}_vr.xml"), encoding="utf-8").read()
    routes = re.findall(r'<vehicle id="([^"]*)"[^>]*>\s*<route edges="([^"]*)"', vr)
    cars = [d for d in trips if d["vType"] == "car_passenger"]
    done_pax = sum(1 for _, body in persons if re.findall(r'arrival="([-\d.]+)"', body) and min(map(float, re.findall(r'arrival="([-\d.]+)"', body))) >= 0)
    return {
        "boardings": sum(int(float(d["loadedPersons"])) for d in stops),
        "alightings": sum(int(float(d["unloadedPersons"])) for d in stops),
        "metrobus_stop_visits": sum(1 for d in stops if d["type"] == "metrobus"),
        "pax_completed_pct": 100 * done_pax / len(persons),
        "car_completed_pct": 100 * sum(1 for d in cars if float(d["arrival"]) >= 0) / len(cars),
        "car_mean_duration_s": st.mean(float(d["duration"]) for d in cars),
        "cars_crossing_sofia": sum(1 for i, e in routes if i.startswith("car") and SOFIA & set(e.split())),
    }


def ci95(values):
    m = st.mean(values)
    return m, 2.262 * st.stdev(values) / math.sqrt(len(values))  # t(0.975, df=9)


if __name__ == "__main__":
    out = {}
    for scen in ["base", "cenA"]:
        rows = [metrics(scen, s) for s in range(1, 11)]
        out[scen] = rows
        for k in rows[0]:
            m, c = ci95([r[k] for r in rows])
            print(f"{scen:5s} {k:22s} {m:10.2f} +- {c:6.2f}")
    with open(os.path.join(RAW, "..", "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
