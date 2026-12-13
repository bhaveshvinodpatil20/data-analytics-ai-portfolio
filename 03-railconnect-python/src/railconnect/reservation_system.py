import csv
import json
import secrets
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile

from filelock import FileLock, Timeout

from .exceptions import InvalidPNRError, SeatUnavailableError, TrainNotFoundError
from .models import DATA_DIR, TRAIN_TYPES, Booking, Passenger, Station, Ticket, Train
from .validators import matches, validate_passenger

WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


@dataclass(frozen=True)
class Journey:
    train: Train
    source: str
    destination: str
    journey_date: date
    departure: str
    arrival: str
    arrival_date: date
    distance_km: int


class ReservationSystem:
    def __init__(self, data_dir=DATA_DIR, *, persist=True):
        data_dir = Path(data_dir)
        self.storage = data_dir / "bookings.json" if persist else None
        self.stations = {row["code"]: Station(**row) for row in read_csv(data_dir / "stations.csv")}
        self.trains = {}
        for row in read_csv(data_dir / "trains.csv"):
            row["distance_km"] = int(row["distance_km"])
            self.trains[row["number"]] = TRAIN_TYPES.get(row["type"], Train)(**row)
        self.routes = defaultdict(dict)
        stops = sorted(read_csv(data_dir / "routes.csv"), key=lambda row: int(row["stop_order"]))
        for row in stops:
            self.routes[row["train_number"]][row["station_code"]] = row
        self.inventory = defaultdict(dict)
        for row in read_csv(data_dir / "seat_inventory.csv"):
            self.inventory[row["train_number"]][row["class"]] = int(row["total_seats"])
        self.bookings = {}
        self._saved_text = self._read_storage()
        if self._saved_text is not None:
            for row in json.loads(self._saved_text):
                ticket = row.pop("ticket")
                ticket["passenger"] = Passenger(**ticket["passenger"])
                row["journey_date"] = date.fromisoformat(row["journey_date"])
                self.bookings[row["pnr"]] = Booking(**row, ticket=Ticket(**ticket))

    def _read_storage(self):
        if self.storage is not None:
            try:
                return self.storage.read_text(encoding="utf-8")
            except FileNotFoundError:
                return None
        return None

    def _save(self):
        if self.storage is None:
            return
        rows = [asdict(booking) for booking in self.bookings.values()]
        # A failed write leaves the previous booking file readable.
        with NamedTemporaryFile(dir=self.storage.parent, delete=False) as file:
            temporary = Path(file.name)
        try:
            content = json.dumps(rows, default=date.isoformat, indent=2)
            temporary.write_text(content, encoding="utf-8")
            with FileLock(self.storage.with_suffix(".lock"), timeout=5):
                if self._read_storage() != self._saved_text:
                    raise OSError("Bookings changed in another session. Please retry.")
                temporary.replace(self.storage)
                self._saved_text = content
        except Timeout as error:
            raise OSError("Booking storage is busy. Please retry.") from error
        finally:
            temporary.unlink(missing_ok=True)

    def _train(self, number):
        if not matches("train_number", number) or number not in self.trains:
            raise TrainNotFoundError("Enter a known five-digit train number.")
        return self.trains[number]

    def _run_date(self, number, source, journey_date):
        return journey_date - timedelta(days=int(self.routes[number][source]["day"]) - 1)

    def _journey(self, train, source, destination, journey_date):
        stops = self.routes[train.number]
        start, end = stops.get(source), stops.get(destination)
        if not start or not end or int(start["stop_order"]) >= int(end["stop_order"]):
            return None
        run_date = self._run_date(train.number, source, journey_date)
        if WEEKDAYS[run_date.weekday()] not in train.running_days.split("|"):
            return None
        return Journey(train, source, destination, journey_date, start["departure"], end["arrival"],
                       run_date + timedelta(days=int(end["arrival_day"]) - 1),
                       int(end["distance_km"]) - int(start["distance_km"]))

    def search(self, source, destination, journey_date):
        journeys = [self._journey(train, source, destination, journey_date)
                    for train in self.trains.values()]
        return sorted((journey for journey in journeys if journey), key=lambda journey: journey.departure)

    def _limits(self, number, travel_class):
        if travel_class not in self.inventory[number]:
            raise SeatUnavailableError("This class is unavailable on the selected train.")
        seats = self.inventory[number][travel_class]
        # RAC is a separate quota. WL is a capped queue.
        return {"CNF": seats, "RAC": max(1, seats // 10), "WL": max(1, seats // 5)}

    def _segment(self, number, source, destination):
        stops = self.routes[number]
        return range(int(stops[source]["stop_order"]), int(stops[destination]["stop_order"]))

    def availability(self, number, source, destination, journey_date, travel_class):
        train = self._train(number)
        if self._journey(train, source, destination, journey_date) is None:
            raise SeatUnavailableError("This train does not serve that journey on the selected date.")
        limits = self._limits(number, travel_class)
        run_date = self._run_date(number, source, journey_date)
        segment = self._segment(number, source, destination)
        counts = {status: defaultdict(int) for status in limits}
        for booking in self.bookings.values():
            if (booking.train_number == number and booking.travel_class == travel_class
                    and booking.status in limits
                    and self._run_date(number, booking.source, booking.journey_date) == run_date):
                for leg in self._segment(number, booking.source, booking.destination):
                    counts[booking.status][leg] += 1
        return {status: limit - max(counts[status][leg] for leg in segment)
                for status, limit in limits.items()}

    def book(self, number, source, destination, journey_date, travel_class, passenger):
        validate_passenger(passenger)
        if journey_date < date.today():
            raise SeatUnavailableError("Choose today or a future journey date.")
        available = self.availability(number, source, destination, journey_date, travel_class)
        status = next((status for status, remaining in available.items() if remaining > 0), None)
        if status is None:
            raise SeatUnavailableError("The confirmed, RAC and waitlist quotas are full.")
        journey = self._journey(self.trains[number], source, destination, journey_date)
        fare = journey.train.fare(travel_class, journey.distance_km)
        while True:
            pnr = str(1_000_000_000 + secrets.randbelow(9_000_000_000))
            if pnr not in self.bookings:
                break
        booking = Booking(pnr, number, journey_date, source, destination, travel_class,
                          Ticket(passenger, fare, status))
        self.bookings[pnr] = booking
        try:
            self._save()
        except OSError:
            del self.bookings[pnr]
            raise
        return booking

    def pnr_status(self, pnr):
        if not matches("pnr", pnr) or pnr not in self.bookings:
            raise InvalidPNRError("Enter a known 10-digit PNR.")
        return self.bookings[pnr]

    def cancel(self, pnr):
        booking = self.pnr_status(pnr)
        today = date.today()
        if booking.status == "CANCELLED" or booking.journey_date < today:
            raise SeatUnavailableError("This ticket can no longer be cancelled.")
        previous = booking.status
        percent = {"WL": 100, "RAC": 90, "CNF": 80 if booking.journey_date > today else 50}
        booking.refund = booking.ticket.fare * percent[previous] // 100
        booking.ticket.status = "CANCELLED"
        changed = []
        run_date = self._run_date(booking.train_number, booking.source, booking.journey_date)
        # Keep queue order and prioritize RAC over WL for a confirmed seat.
        for current in ("RAC", "WL"):
            for queued in self.bookings.values():
                if (queued.status != current or queued.train_number != booking.train_number
                        or queued.travel_class != booking.travel_class or queued.journey_date < today
                        or self._run_date(queued.train_number, queued.source, queued.journey_date) != run_date):
                    continue
                available = self.availability(queued.train_number, queued.source, queued.destination,
                                              queued.journey_date, queued.travel_class)
                for target in (("CNF",) if current == "RAC" else ("CNF", "RAC")):
                    if available[target] > 0:
                        changed.append((queued, current))
                        queued.ticket.status = target
                        break
        try:
            self._save()
        except OSError:
            booking.ticket.status = previous
            booking.refund = 0
            for queued, status in changed:
                queued.ticket.status = status
            raise
        return booking

    def my_bookings(self, mobile):
        return [booking for booking in self.bookings.values() if booking.ticket.passenger.mobile == mobile]
