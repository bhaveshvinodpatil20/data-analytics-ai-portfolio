"""Build the reservation catalogue and a repeatable 2025 booking history."""
import csv
import random
from datetime import date, timedelta

from railconnect.models import DATA_DIR, TRAIN_TYPES, Train

STATIONS = """NDLS|New Delhi|New Delhi|Delhi|NR
NZM|Hazrat Nizamuddin|New Delhi|Delhi|NR
AGC|Agra Cantt|Agra|Uttar Pradesh|NCR
GWL|Gwalior Junction|Gwalior|Madhya Pradesh|NCR
VGLJ|Virangana Lakshmibai Jhansi|Jhansi|Uttar Pradesh|NCR
BPL|Bhopal Junction|Bhopal|Madhya Pradesh|WCR
NGP|Nagpur Junction|Nagpur|Maharashtra|CR
BPQ|Balharshah Junction|Ballarpur|Maharashtra|CR
SC|Secunderabad Junction|Hyderabad|Telangana|SCR
KZJ|Kazipet Junction|Warangal|Telangana|SCR
BZA|Vijayawada Junction|Vijayawada|Andhra Pradesh|SCR
MAS|MGR Chennai Central|Chennai|Tamil Nadu|SR
AJJ|Arakkonam Junction|Arakkonam|Tamil Nadu|SR
KPD|Katpadi Junction|Vellore|Tamil Nadu|SR
SBC|KSR Bengaluru City|Bengaluru|Karnataka|SWR
MYS|Mysuru Junction|Mysuru|Karnataka|SWR
SA|Salem Junction|Salem|Tamil Nadu|SR
ED|Erode Junction|Erode|Tamil Nadu|SR
CBE|Coimbatore Junction|Coimbatore|Tamil Nadu|SR
PGT|Palakkad Junction|Palakkad|Kerala|SR
TCR|Thrissur|Thrissur|Kerala|SR
ERS|Ernakulam Junction|Kochi|Kerala|SR
TVC|Thiruvananthapuram Central|Thiruvananthapuram|Kerala|SR
CSMT|Chhatrapati Shivaji Maharaj Terminus|Mumbai|Maharashtra|CR
TNA|Thane|Thane|Maharashtra|CR
LNL|Lonavala|Lonavala|Maharashtra|CR
PUNE|Pune Junction|Pune|Maharashtra|CR
MMCT|Mumbai Central|Mumbai|Maharashtra|WR
ST|Surat|Surat|Gujarat|WR
BRC|Vadodara Junction|Vadodara|Gujarat|WR
ADI|Ahmedabad Junction|Ahmedabad|Gujarat|WR
JP|Jaipur Junction|Jaipur|Rajasthan|NWR
AWR|Alwar Junction|Alwar|Rajasthan|NWR
RE|Rewari Junction|Rewari|Haryana|NWR
CNB|Kanpur Central|Kanpur|Uttar Pradesh|NCR
PRYJ|Prayagraj Junction|Prayagraj|Uttar Pradesh|NCR
DDU|Pt Deen Dayal Upadhyaya Junction|Mughalsarai|Uttar Pradesh|ECR
GAYA|Gaya Junction|Gaya|Bihar|ECR
DHN|Dhanbad Junction|Dhanbad|Jharkhand|ECR
HWH|Howrah Junction|Howrah|West Bengal|ER"""

CORRIDORS = [
    ("Capital", "NDLS:0 CNB:440 PRYJ:635 DDU:790 GAYA:995 DHN:1195 HWH:1450", "Rajdhani", "Superfast"),
    ("Western", "MMCT:0 ST:263 BRC:392 ADI:493", "Shatabdi", "Vande Bharat"),
    ("Deccan", "CSMT:0 TNA:34 LNL:128 PUNE:192", "Express", "Superfast"),
    ("Pink City", "NDLS:0 RE:83 AWR:157 JP:308", "Shatabdi", "Express"),
    ("Central", "NDLS:0 AGC:195 GWL:313 VGLJ:411 BPL:702", "Shatabdi", "Vande Bharat"),
    ("Vidarbha", "BPL:0 NGP:389 BPQ:598", "Express", "Superfast"),
    ("Telangana", "BPQ:0 KZJ:237 SC:369", "Express", "Superfast"),
    ("Coromandel", "SC:0 KZJ:132 BZA:350 MAS:785", "Express", "Superfast"),
    ("Cauvery", "MAS:0 AJJ:69 KPD:130 SBC:362 MYS:500", "Shatabdi", "Vande Bharat"),
    ("Kongu", "SBC:0 SA:210 ED:272 CBE:373", "Express", "Superfast"),
    ("Malabar", "CBE:0 PGT:55 TCR:132 ERS:205 TVC:411", "Express", "Vande Bharat"),
    ("Southern Capital", "NZM:0 AGC:187 VGLJ:402 BPL:694 NGP:1083 BPQ:1292 KZJ:1529 SC:1661", "Rajdhani", "Superfast"),
    ("Coastal", "MAS:0 AJJ:69 KPD:130 SA:335 ED:397 CBE:498 PGT:553 TCR:630 ERS:703 TVC:909", "Express", "Superfast"),
    ("Gujarat Link", "PUNE:0 LNL:64 TNA:158 ST:420 BRC:549 ADI:650", "Express", "Superfast"),
    ("Ganga", "PRYJ:0 DDU:155 GAYA:360 DHN:560 HWH:815", "Express", "Superfast"),
]

CLASSES = {
    "Rajdhani": ("3A", "2A", "1A"), "Shatabdi": ("CC",),
    "Express": ("SL", "3A", "2A"), "Superfast": ("SL", "3A", "2A", "1A"),
    "Vande Bharat": ("CC",),
}
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def write_csv(name, headers, rows):
    with (DATA_DIR / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers.split())
        writer.writerows(rows)


def clock(minutes):
    return f"{minutes // 60 % 24:02d}:{minutes % 60:02d}"


def main():
    rng = random.Random(42)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    write_csv("stations.csv", "code name city state zone", (line.split("|") for line in STATIONS.splitlines()))
    trains, routes, inventory = [], [], []
    for name, corridor, *types in CORRIDORS:
        stops = [(code, int(km)) for code, km in (stop.split(":") for stop in corridor.split())]
        distance = stops[-1][1]
        reverse = [(code, distance - km) for code, km in reversed(stops)]
        for kind in types:
            for direction in (stops, reverse):
                number = str(31001 + len(trains))
                start = rng.randrange(6, 23) * 60 + rng.choice((0, 15, 30, 45))
                speed = {"Express": 55, "Superfast": 68, "Rajdhani": 82,
                         "Shatabdi": 85, "Vande Bharat": 92}[kind]
                days = WEEKDAYS if len(trains) % 3 else tuple(day for day in WEEKDAYS if day != "Tue")
                arrival = start + distance * 60 // speed + (len(direction) - 2) * 5
                train = TRAIN_TYPES.get(kind, Train)(number, f"{name} {kind}", kind,
                                                    direction[0][0], direction[-1][0], clock(start),
                                                    clock(arrival), distance, "|".join(days))
                trains.append(train)
                for index, (code, km) in enumerate(direction):
                    at = start + km * 60 // speed + max(0, index - 1) * 5
                    departs = at + (5 if 0 < index < len(direction) - 1 else 0)
                    routes.append((number, index + 1, code, clock(at) if index else "",
                                   clock(departs) if index < len(direction) - 1 else "",
                                   departs // 1440 + 1, at // 1440 + 1, km))
                for travel_class in CLASSES[kind]:
                    coaches = rng.randint(1, 4) if travel_class != "1A" else 1
                    capacity = {"SL": 72, "3A": 64, "2A": 46, "1A": 18, "CC": 78}
                    inventory.append((number, travel_class, coaches * capacity[travel_class]))
    write_csv("trains.csv", "number name type source destination departure arrival distance_km running_days",
              ((t.number, t.name, t.type, t.source, t.destination, t.departure, t.arrival,
                t.distance_km, t.running_days) for t in trains))
    write_csv("routes.csv", "train_number stop_order station_code arrival departure day arrival_day distance_km", routes)
    write_csv("seat_inventory.csv", "train_number class total_seats", inventory)

    history = []
    popularity = [3 if train.source in ("NDLS", "MMCT", "MAS") else 1 for train in trains]
    waitlist_weights = {"Rajdhani": 13, "Shatabdi": 8, "Express": 16, "Superfast": 20, "Vande Bharat": 11}
    for index in range(6000):
        train = rng.choices(trains, weights=popularity)[0]
        journey = date(2025, 1, 1) + timedelta(days=rng.randrange(365))
        while WEEKDAYS[journey.weekday()] not in train.running_days.split("|"):
            journey = date(2025, 1, 1) + timedelta(days=rng.randrange(365))
        travel_class = rng.choice(CLASSES[train.type])
        count = rng.choices((1, 2, 3, 4), weights=(55, 30, 10, 5))[0]
        wl = waitlist_weights[train.type]
        status = rng.choices(("CNF", "RAC", "WL", "CANCELLED"), weights=(83 - wl, 9, wl, 8))[0]
        channel = rng.choices(("Web", "Mobile", "Counter"), weights=(32, 58, 10))[0]
        lead = min(60, int(rng.expovariate(1 / 13)))
        history.append((2_000_000_000 + index, train.number, journey, travel_class, count,
                        train.fare(travel_class) * count, status, channel, lead))
    write_csv("bookings_history.csv",
              "pnr train date class passengers fare status booking_channel booked_days_before_journey", history)
    print(f"{len(STATIONS.splitlines())} stations, {len(trains)} trains, "
          f"{len(routes)} stops, {len(inventory)} inventory rows, {len(history)} bookings")


if __name__ == "__main__":
    main()
