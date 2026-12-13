# RailConnect — Railway Reservation System

![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB)
![Streamlit](https://img.shields.io/badge/Streamlit-D8394C)
![pytest](https://img.shields.io/badge/pytest-8.3-0A9EDC)

## Business Problem

A passenger needs to find a direct service, see whether a seat is available for the part of the route they plan to travel, and check their PNR after a cancellation moves the queue. This portfolio simulation builds that workflow from a simple fare calculator and uses a separate booking history to examine demand and waitlists.

## Dataset

Run `src/generate_data.py` with Python 3.11 to reproduce the catalogue and simulated 2025 booking history with seed 42. Service numbers, timetables, capacities, fares and policies are illustrative.

- `stations.csv` contains 40 station codes with names, cities, states and railway zones.
- `trains.csv` contains 60 services across Rajdhani, Shatabdi, Express, Superfast and Vande Bharat, with endpoints, timetable and running weekdays.
- `routes.csv` contains 308 ordered stop records with cumulative distance, arrival and departure times, and day offsets.
- `seat_inventory.csv` contains 168 train/class capacity records across SL, 3A, 2A, 1A and CC.
- `bookings_history.csv` contains 6,000 simulated PNRs with journey date, train, class, passenger count, total fare, status, channel and lead time.
- `data/raw/wikipedia_stations.html` is the offline snapshot behind `scraped_stations.csv`. The scraped list is a separate exercise. The source article provides attribution and license information. [Wikipedia station list](https://en.wikipedia.org/wiki/List_of_railway_stations_in_India)
- The CLI creates `data/bookings.json` on the first successful write. Each live PNR covers one passenger. Streamlit keeps its bookings in the browser session.

Fare per passenger is the fixed class charge plus the segment distance times the class rate, then multiplied by 1.25 for Rajdhani or 1.15 for Shatabdi. The result rounds to the nearest rupee, with halves rounded up. Fixed charge and per-kilometre rate in INR are SL (50, 0.45), 3A (100, 1.05), 2A (150, 1.55), 1A (220, 2.50), CC (80, 0.90).

## Architecture

### Learning path

```mermaid
flowchart LR
    A["Stage 1 · Basics"] --> B["Stage 2 · Control flow"]
    B --> C["Stage 3 · Data structures"]
    C --> D["Stage 4 · Functions"]
    D --> E["Stage 5 · Classes"]
    E --> F["Stage 6 · Files and exceptions"]
    F --> G["Stage 7 · Regex and scraping"]
    G --> H["RailConnect CLI and Streamlit"]
```

### Reservation models

```mermaid
classDiagram
    Train <|-- RajdhaniTrain
    Train <|-- ShatabdiTrain
    Train --> Station : route
    Booking --> Train : train number
    Booking *-- Ticket
    Ticket *-- Passenger
    class Station {
        +str code
        +str name
    }
    class Train {
        +str number
        +fare(travel_class, distance_km)
    }
    class Passenger {
        +str name
        +int age
    }
    class Booking {
        +str pnr
        +date journey_date
        +str status
    }
    class Ticket {
        +int fare
        +str status
    }
```

### Booking allocation

```mermaid
flowchart TD
    A["Check each leg in the requested segment"] --> B{"Confirmed space?"}
    B -->|Yes| C["Issue CNF"]
    B -->|No| D{"RAC quota open?"}
    D -->|Yes| E["Issue RAC"]
    D -->|No| F{"Waitlist quota open?"}
    F -->|Yes| G["Issue WL"]
    F -->|No| H["Report unavailable"]
    C --> I["Store PNR"]
    E --> I
    G --> I
```

### Book ticket

```mermaid
sequenceDiagram
    actor User
    participant UI as CLI or Streamlit
    participant Validator
    participant System as ReservationSystem
    participant Storage as JSON or session state
    User->>UI: Enter journey and passenger details
    UI->>Validator: Check passenger fields
    alt Valid details
        UI->>System: Request reservation
        System->>Validator: Validate booking input
        System->>System: Check capacity and calculate fare
        System->>Storage: Save booking with PNR
        System-->>UI: Return PNR and status
        UI-->>User: Show ticket
    else Invalid details
        Validator-->>UI: Return validation messages
        UI-->>User: Show fields to correct
    end
```

### Wikipedia scraping

```mermaid
flowchart TD
    A["Check robots.txt and fetch with timeout"] --> B{"Fetch allowed and table usable?"}
    B -->|Yes| C["Save raw HTML snapshot"]
    B -->|No| D["Read saved HTML snapshot"]
    C --> E["Parse station table with BeautifulSoup"]
    D --> E
    E --> F["Clean footnotes and spaces with regex"]
    F --> G["Write scraped_stations.csv"]
```

## Step-by-step workflow

1. Run `stage1_basics.py` to convert a distance to a fare. Casting makes the input usable in arithmetic. _Screenshot to add — fare prompt._
2. Run `stage2_control_flow.py` to allocate seats with conditions and loops. The loop stops when the seats run out. _Screenshot to add — availability output._
3. Run `stage3_data_structures.py` to look up stations and display stops in order. Dictionaries provide lookup and lists preserve order. _Screenshot to add — route display._
4. Run `stage4_functions.py` to quote several fares with reusable rules. Default arguments supply a rate and keyword arguments override it. _Screenshot to add — fare quotes._
5. Run `stage5_oop.py` to reserve seats through a class interface and override fare behavior for premium trains. _Screenshot to add — train objects and fares._
6. Run `stage6_files_exceptions.py` to write and read a route in CSV and JSON. Specific exceptions handle an empty route or I/O failure. _Screenshot to add — export and error output._
7. Run `stage7_regex_scraping.py` to check a PNR and parse the saved HTML. The snapshot makes the example reproducible offline. _Screenshot to add — cleaned station records._
8. Search, book, look up a PNR and cancel in the CLI or hub. Capacity is tracked per leg of each scheduled run, so seats can be reused on non-overlapping segments. RAC slots are 10% of confirmed capacity and WL slots are 20%, rounded down with a minimum of one slot each. Cancellation offers confirmed space to eligible RAC tickets first, then processes WL tickets in booking order. _Screenshot to add — search results, booking PNR and cancellation._
9. Open Analytics to compare classes, train types and routes. Booking counts use PNRs and revenue sums confirmed and RAC fares. _Screenshot to add — charts and cancellation rate._

The refund is 100% for WL, 90% for RAC, and 80% for CNF before the boarding day or 50% on that day. Refunds round down to whole rupees. Past journeys are closed to cancellations.

## Key Insights

- Chair Car (CC) accounted for 2,084 of 6,000 bookings (34.7%), followed by 3A with 1,225 (20.4%).
- Superfast had the highest waitlist rate at 19.8% (357 of 1,805), while Shatabdi had the lowest at 7.8% (88 of 1,129).
- 477 bookings were cancelled, a cancellation rate of 7.95%. There were 4,064 CNF bookings, 581 RAC and 878 WL.
- Mumbai Central to Ahmedabad (MMCT → ADI) was busiest with 455 bookings. New Delhi to Howrah (NDLS → HWH) had the highest confirmed and RAC fare total at ₹12,44,451 out of ₹74,61,839 across all routes.
- Median lead time was 8 days. 2,733 bookings (45.6%) were made within 7 days of travel.

## How to run locally

Run these PowerShell commands from the portfolio root using the existing Python 3.11 virtual environment.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe 03-railconnect-python/src/generate_data.py
$env:PYTHONPATH = "03-railconnect-python/src"
.venv\Scripts\python.exe -m railconnect.scraper
.venv\Scripts\python.exe -m railconnect.scraper --offline
.venv\Scripts\python.exe -m railconnect
.venv\Scripts\python.exe -m pytest 03-railconnect-python
.venv\Scripts\python.exe -m streamlit run hub/Home.py
```

For the learning scripts, run `.venv\Scripts\python.exe 03-railconnect-python/learning_path/stage1_basics.py` and repeat with the other stage filenames. For a sample journey, search NDLS to HWH and select one of the services returned.

## Live Demo

[Open RailConnect in the local Analytics Hub](http://localhost:8501/RailConnect) after starting Streamlit. The portfolio currently has a local demo link.

## Skills demonstrated

- Python control flow, collections, functions, classes, inheritance and typed data models
- Regex validation, custom exceptions, CSV and JSON I/O and HTML scraping with offline fallback
- Route searches, capacity allocation, queue promotion and refund rules
- pytest, pandas aggregation, Plotly charts and Streamlit session state

## What I learned

- Keeping validation and fare rules in the package lets the CLI and hub use the same behavior.
- Separating boarding date from origin departure date keeps overnight passengers on the correct train run.
- Computing capacity across each leg makes it possible to sell the same capacity again after a passenger gets off.
- Using tiny capacities in tests makes it easy to exercise a full waitlist and verify the order of promotions.

## Interview Questions

1. **What are the four OOP pillars?** Encapsulation groups state and behavior, abstraction presents a focused interface, inheritance shares behavior across related classes, and polymorphism lets subclasses respond differently through the same interface.
2. **When would you use a list or a tuple?** Use a list for a collection that changes, such as a growing set of results. Use a tuple for a fixed record or an immutable sequence.
3. **How do dictionaries and sets differ?** A dictionary maps keys to values, as the station index does. A set keeps unique values and supports efficient membership checks.
4. **When do `except`, `else` and `finally` run?** `except` handles matching exceptions, `else` runs on successful completion of the try block, and `finally` runs when leaving it.
5. **Why use `re.fullmatch` for PNRs?** It requires the entire string to conform to the ten-digit pattern, including its final character.
6. **What does a generator do?** It yields values on demand and resumes from its last position. The CLI can pass a generator of table rows to its formatter.
7. **What are `*args` and `**kwargs`?** They collect extra positional arguments into a tuple and extra keyword arguments into a dictionary, as the stage 4 quote function demonstrates.
8. **What does a context manager do?** It manages setup and cleanup around a block. Opening a CSV with `with` closes the file when the block ends, including on errors.
9. **Why use `Decimal` for fares?** It represents the decimal rates exactly and lets the fare rule specify how to round halves.
10. **How would you test FIFO promotion?** Fill confirmed and RAC capacity, create multiple waitlisted bookings, cancel a confirmed ticket and assert that the earliest eligible passengers move up in order.

## Authors

- Bhavesh Patil
- Raj Patil
