import sys

from brew import brew
from water import water


def main():
    print("--- ☕ The Engineering Coffee Water Calculator ☕ ---\n")
    if len(sys.argv) == 2:
        match sys.argv[1]:
            case "water":
                water()
                return
            case "brew":
                brew()
                return

    print("Please choose a function:")
    print("1. Water Mineralization Calculator")
    print("2. Brew and Dose Calculator")
    print("3. Both Water & Brew")
    choice = input("Choice (1-3): ")

    match choice:
        case "1":
            water()
        case "2":
            brew()
        case _:
            input_vol = brew()

            print("")
            print("=" * 30)
            print("")

            water(input_vol)


if __name__ == "__main__":
    main()
