"""Conditions and loops check whether a small group can get confirmed seats."""


def main():
    for requested in (0, 2, 4, 7):
        if requested <= 0:
            continue
        remaining = 3
        assigned = 0
        while assigned < requested:
            if remaining == 0:
                break
            remaining -= 1
            assigned += 1
        if assigned == requested:
            print(f"{requested} requested: fully confirmed")
        elif assigned:
            print(f"{requested} requested: {assigned} confirmed, {requested - assigned} waiting")
        else:
            print("No confirmed seats")


if __name__ == "__main__":
    main()
