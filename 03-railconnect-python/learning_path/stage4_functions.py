"""Functions use defaults, keyword arguments, variable arguments and local scope."""
from math import ceil

FIXED_CHARGE = 50


def fare(distance, rate=0.45):
    subtotal = FIXED_CHARGE + distance * rate
    return ceil(subtotal)


def quote(*distances, **options):
    estimates = map(lambda distance: fare(distance, **options), distances)
    return list(filter(lambda amount: amount <= 300, estimates))


if __name__ == "__main__":
    print("Single fare:", fare(310))
    print("Quotes under INR 301:", quote(120, 310, 700, rate=0.55))
