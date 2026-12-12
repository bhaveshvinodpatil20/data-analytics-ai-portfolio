"""Objects encapsulate remaining seats and subclasses override fare behavior."""


class Train:
    def __init__(self, name, seats):
        self.name = name
        self._seats = seats

    @property
    def seats(self):
        return self._seats

    def reserve(self):
        if self._seats > 0:
            self._seats -= 1
            return True
        return False

    def fare(self, distance):
        return 50 + 0.45 * distance

    def __str__(self):
        return f"{self.name}: {self.seats} seats"


class PremiumTrain(Train):
    def fare(self, distance):
        return super().fare(distance) * 1.25


if __name__ == "__main__":
    for service in (Train("Express", 3), PremiumTrain("Rajdhani", 3)):
        service.reserve()
        print(f"{service}; fare INR {service.fare(310):.2f}")
