from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import ClassVar

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
# Each class has a fixed charge and a per-kilometre charge in rupees.
BASE_FARES = {"SL": (50, "0.45"), "3A": (100, "1.05"), "2A": (150, "1.55"),
              "1A": (220, "2.50"), "CC": (80, "0.90")}


@dataclass(frozen=True)
class Station:
    code: str
    name: str
    city: str
    state: str
    zone: str


@dataclass(frozen=True)
class Train:
    number: str
    name: str
    type: str
    source: str
    destination: str
    departure: str
    arrival: str
    distance_km: int
    running_days: str
    fare_multiplier: ClassVar[Decimal] = Decimal("1")

    def fare(self, travel_class, distance_km=None):
        fixed, rate = BASE_FARES[travel_class]
        distance = self.distance_km if distance_km is None else distance_km
        amount = (fixed + Decimal(rate) * distance) * self.fare_multiplier
        return int(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


class RajdhaniTrain(Train):
    fare_multiplier = Decimal("1.25")


class ShatabdiTrain(Train):
    fare_multiplier = Decimal("1.15")


TRAIN_TYPES = {"Rajdhani": RajdhaniTrain, "Shatabdi": ShatabdiTrain}


@dataclass(frozen=True)
class Passenger:
    name: str
    age: int
    mobile: str
    email: str


@dataclass
class Ticket:
    passenger: Passenger
    fare: int
    status: str


@dataclass
class Booking:
    pnr: str
    train_number: str
    journey_date: date
    source: str
    destination: str
    travel_class: str
    ticket: Ticket
    refund: int = 0

    @property
    def status(self):
        return self.ticket.status
