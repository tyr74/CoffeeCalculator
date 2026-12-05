import sys

from coffee_lib import BrewMethod, BrewRatio, HotPourOver, IcedPourOver, Volume


def brew():
    methods: list[type[BrewMethod]] = [HotPourOver, IcedPourOver]

    print(
        "Enter desired volume of finished coffee (mL, oz >2), or coffee dose (g, oz <2): "
    )
    target_in = input("> ")

    print("Enter coffee to water ratio (C:W, g/L):")
    ratio_in = input("> ")
    ratio = BrewRatio.parse_str(ratio_in)

    print("Choose your desired brew method: ")
    for idx, method in enumerate(methods):
        print(f"{idx+1}. " + method.name)

    method = input("Choice: ")
    match method:
        case "1":
            method = methods[0]
        case "2":
            method = methods[1]
        case _:
            sys.exit("No brew method chosen")

    if target_in.strip()[-1] == "g":
        dose = float(target_in.strip().split()[0])
        brew = method.from_coffee_dose(dose, ratio.g_L)
        target_vol = brew.target_vol
    elif target_in.strip()[-2:] == "oz" and float(target_in.strip().split()[0]) <= 2:
        print("Ounces coffee dose.")
        dose = 28.34952 * float(target_in.strip().split()[0])
        brew = method.from_coffee_dose(dose, ratio.g_L)
        target_vol = brew.target_vol
    else:
        print("Ounces target vol")
        target_vol = Volume.parse_str(target_in)
        brew = method.from_liter_water(target_vol, ratio.g_L)
        dose = brew.coffee_dose

    input_vol = brew.input_water

    actual_vol = input_vol + Volume(10, "mL")

    print(f"\nRECIPE FOR: {target_vol} ")
    print("=" * 30)
    print(f"Coffee: {brew.coffee_dose:.1f} g @ " + str(ratio))
    print("Input Water: " + str(actual_vol) + f" ({actual_vol.grams_water:.1f} g)")
    if brew.grams_ice != 0:
        print(f"Ice: {brew.grams_ice:.1f} g")

    return actual_vol
