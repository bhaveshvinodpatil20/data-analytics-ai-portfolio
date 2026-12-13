"""Variables, types, operators and casting turn input into an estimated fare."""


def main():
    try:
        kilometres = float(input("Distance in km [310]: ") or "310")
    except EOFError:
        kilometres = 310.0
    except ValueError:
        print("Enter a numeric distance.")
        return
    fixed_charge = 50
    rate_per_km = 0.45
    fare = fixed_charge + kilometres * rate_per_km
    print(f"Sleeper fare estimate: INR {fare:.2f}")


if __name__ == "__main__":
    main()
