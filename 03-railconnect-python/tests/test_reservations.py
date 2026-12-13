import shutil
from datetime import date, timedelta

import pytest

from railconnect.exceptions import InvalidPassengerError, InvalidPNRError, SeatUnavailableError, TrainNotFoundError
from railconnect.models import DATA_DIR, Passenger, RajdhaniTrain, ShatabdiTrain, Train
from railconnect.reservation_system import ReservationSystem
from railconnect.validators import matches, validate_passenger

PASSENGER = Passenger("Asha Patil", 28, "9876543210", "asha@example.com")
TRAIN = "31001"
JOURNEY = date.today() + timedelta(days=(2 - date.today().weekday()) % 7 + 7)


@pytest.fixture
def system(tmp_path):
    for name in ("stations.csv", "trains.csv", "routes.csv", "seat_inventory.csv"):
        shutil.copyfile(DATA_DIR / name, tmp_path / name)
    app = ReservationSystem(tmp_path)
    app.inventory[TRAIN]["3A"] = 1
    return app


def book(system, source="NDLS", destination="HWH", when=JOURNEY):
    return system.book(TRAIN, source, destination, when, "3A", PASSENGER)


@pytest.mark.parametrize(("field", "value", "expected"), [
    ("pnr", "1234567890", True), ("pnr", "1234567890\n", False),
    ("train_number", "03101", True), ("train_number", "3101", False),
    ("mobile", "6123456789", True), ("mobile", "5123456789", False),
    ("email", "asha.p+rail@example.com", True), ("email", "asha@example", False),
    ("name", "Anita D'Souza", True), ("name", "Anita2", False),
])
def test_regex(field, value, expected):
    assert matches(field, value) is expected


@pytest.mark.parametrize("age", [0, 121, True, "28"])
def test_rejects_bad_age(age):
    with pytest.raises(InvalidPassengerError):
        validate_passenger(Passenger(PASSENGER.name, age, PASSENGER.mobile, PASSENGER.email))


@pytest.mark.parametrize(("model", "expected"), [(Train, 205), (RajdhaniTrain, 256), (ShatabdiTrain, 236)])
def test_fare_multipliers(model, expected):
    train = model(TRAIN, "Test", "Express", "NDLS", "HWH", "07:00", "15:00", 500, "Mon")
    assert train.fare("3A", 100) == expected


def test_allocation_and_exhaustion(system):
    assert [book(system).status for _ in range(3)] == ["CNF", "RAC", "WL"]
    with pytest.raises(SeatUnavailableError):
        book(system)


def test_cancellation_refund_and_promotion(system):
    first, second, third = [book(system) for _ in range(3)]
    assert system.cancel(first.pnr).refund == first.ticket.fare * 80 // 100
    assert (first.status, second.status, third.status) == ("CANCELLED", "CNF", "RAC")
    restored = ReservationSystem(system.storage.parent)
    assert restored.pnr_status(third.pnr).status == "RAC"
    with pytest.raises(SeatUnavailableError):
        system.cancel(first.pnr)


def test_cancel_waitlist_refunds_in_full(system):
    first, second, third = [book(system) for _ in range(3)]
    assert system.cancel(third.pnr).refund == third.ticket.fare
    assert (first.status, second.status) == ("CNF", "RAC")


def test_disjoint_segments_reuse_capacity(system):
    assert book(system, "NDLS", "CNB").status == "CNF"
    assert book(system, "CNB", "PRYJ").status == "CNF"
    assert book(system, "NDLS", "PRYJ").status == "RAC"


def test_overnight_boarding_uses_origin_departure_weekday(system):
    number = "31004"
    system.inventory[number]["3A"] = 1
    stop = system.routes[number]["CNB"]
    assert int(stop["day"]) > 1
    tuesday = JOURNEY - timedelta(days=1)
    offset = timedelta(days=int(stop["day"]) - 1)
    assert number not in [j.train.number for j in system.search("CNB", "NDLS", tuesday + offset)]
    assert number in [j.train.number for j in system.search("CNB", "NDLS", JOURNEY + offset)]
    full = system.book(number, "HWH", "NDLS", JOURNEY, "3A", PASSENGER)
    local = system.book(number, "CNB", "NDLS", JOURNEY + offset, "3A", PASSENGER)
    assert local.status == "RAC"
    system.cancel(full.pnr)
    assert local.status == "CNF"


@pytest.mark.parametrize("pnr", ["12", "9999999999"])
def test_unknown_pnr(system, pnr):
    with pytest.raises(InvalidPNRError):
        system.pnr_status(pnr)


def test_unknown_train(system):
    with pytest.raises(TrainNotFoundError):
        system.availability("99999", "NDLS", "HWH", JOURNEY, "3A")


def test_unavailable_journey_and_class(system):
    with pytest.raises(SeatUnavailableError):
        system.availability(TRAIN, "HWH", "NDLS", JOURNEY, "3A")
    with pytest.raises(SeatUnavailableError):
        system.availability(TRAIN, "NDLS", "HWH", JOURNEY, "SL")


def test_failed_write_rolls_back_booking(system, monkeypatch):
    def fail():
        raise OSError("disk error")

    monkeypatch.setattr(system, "_save", fail)
    with pytest.raises(OSError):
        book(system)
    assert system.bookings == {}


def test_stale_storage_cannot_overwrite_another_booking(system):
    other_session = ReservationSystem(system.storage.parent)
    first = book(system)
    with pytest.raises(OSError, match="Bookings changed"):
        book(other_session)
    assert list(ReservationSystem(system.storage.parent).bookings) == [first.pnr]
