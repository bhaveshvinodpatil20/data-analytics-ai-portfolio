"""Run the console menu with python -m railconnect."""
from datetime import date

from .models import Passenger
from .reservation_system import ReservationSystem


def table(headers, rows):
    rows = [tuple(map(str, row)) for row in rows]
    if not rows:
        print("No records found.")
        return
    widths = [max(map(len, values)) for values in zip(headers, *rows)]
    print("  ".join(value.ljust(width) for value, width in zip(headers, widths)))
    print("  ".join("-" * width for width in widths))
    for row in rows:
        print("  ".join(value.ljust(width) for value, width in zip(row, widths)))


def journey_prompt():
    source = input("From station code: ").strip().upper()
    destination = input("To station code: ").strip().upper()
    when = date.fromisoformat(input("Journey date (YYYY-MM-DD): ").strip())
    return source, destination, when


def show_bookings(bookings):
    table(("PNR", "Train", "Date", "From", "To", "Class", "Status", "Fare INR", "Refund INR"),
          ((b.pnr, b.train_number, b.journey_date, b.source, b.destination, b.travel_class,
            b.status, b.ticket.fare, b.refund) for b in bookings))


def main():
    while True:
        print("\nRailConnect | 1 Search | 2 Availability | 3 Book | 4 PNR status | "
              "5 Cancel | 6 My bookings | 7 Exit")
        try:
            choice = input("Choose: ").strip()
            if choice == "7":
                return
            system = ReservationSystem()
            if choice == "1":
                table(("Train", "Name", "Departs", "Arrives", "Arrival date", "Km"),
                      ((j.train.number, j.train.name, j.departure, j.arrival, j.arrival_date,
                        j.distance_km) for j in system.search(*journey_prompt())))
            elif choice in ("2", "3"):
                number = input("Train number: ").strip()
                journey = journey_prompt()
                travel_class = input("Class (SL/3A/2A/1A/CC): ").strip().upper()
                if choice == "2":
                    table(("Status", "Remaining"), system.availability(number, *journey, travel_class).items())
                else:
                    passenger = Passenger(input("Name: ").strip(), int(input("Age: ")),
                                          input("Mobile: ").strip(), input("Email: ").strip())
                    show_bookings([system.book(number, *journey, travel_class, passenger)])
            elif choice == "4":
                show_bookings([system.pnr_status(input("PNR: ").strip())])
            elif choice == "5":
                show_bookings([system.cancel(input("PNR: ").strip())])
            elif choice == "6":
                show_bookings(system.my_bookings(input("Mobile: ").strip()))
            else:
                print("Choose a menu number from 1 to 7.")
        except (ValueError, OSError) as error:
            print(f"Error: {error}")
        except (EOFError, KeyboardInterrupt):
            print()
            return
