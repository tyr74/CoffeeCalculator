import sys

from coffee_lib import (
    BAKING_SODA,
    EPSOM_SALT,
    BrewMethod,
    BrewRatio,
    HotPourOver,
    IcedPourOver,
    ProfileRegistry,
    StockSolution,
    Volume,
    WaterProfile,
)


def main():
    print("--- ☕ The Engineering Coffee Water Calculator ☕ ---\n")

    # --- STEP A: DEFINE YOUR STOCK SOLUTIONS ---
    # We use the "High Gain" (10x) Recipe

    # Buffer Stock: 16.8g Baking Soda in 1 Liter
    buffer_stock = StockSolution(
        chemical=BAKING_SODA, solute_mass_g=16.79, solvent_vol=Volume(1.0, "L")
    )

    # Hardness Stock
    hardness_stock = StockSolution(
        chemical=EPSOM_SALT, solute_mass_g=24.63, solvent_vol=Volume(1.0, "L")
    )

    print("Calculated Stock Strengths (Verification):")
    print(f"  Buffer Stock:  {buffer_stock.ppm_strength:.1f} PPM (as CaCO3)")
    print(f"  Hardness Stock:  {hardness_stock.ppm_strength:.1f} PPM (as CaCO3)")
    print("-" * 50)

    methods: list[type[BrewMethod]] = [HotPourOver, IcedPourOver]

    # --- STEP B: GET USER INPUT ---

    print(
        "Enter desired volume of finished coffee (mL, oz) or desired coffee dose (g):"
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
    else:
        target_vol = Volume.parse_str(target_in)
        brew = method.from_liter_water(target_vol, ratio.g_L)
        dose = brew.coffee_dose

    input_vol = brew.input_water

    actual_vol = input_vol + Volume(10, "mL")

    profiles = ProfileRegistry.load_from_file("water_profiles.json")

    print("-" * 50)
    # Profiles

    print("Select Profile:")

    if len(profiles) != 0:
        for idx, prof in enumerate(profiles):
            print(f"{idx+1}. " + str(prof))

    print(f"{len(profiles)+1}. New Profile")

    choice = input(
        f"Choice{f" (1-{len(profiles) + 1})" if len(profiles) > 0 else ""}: "
    )

    # Including new profile automatically, but only saving if chosen
    profiles.add(WaterProfile("", 0, 0))

    try:
        prof: WaterProfile = profiles[int(choice) - 1]

        if prof == profiles[-1]:
            prof.name = input("Enter profile name: ")
            prof.hardness = int(input("Enter hardness (PPM as CaCO3): "))
            prof.buffer = int(input("Enter alkalinity (PPM as CaCO3): "))

            profiles.save_to_file("water_profiles.json")
    except ValueError:
        raise ValueError("Non-integer entered for choice of profile.")
    except IndexError:
        raise IndexError("Chosen profile is not in list")

    t_hard, t_alk = prof.hardness, prof.buffer

    # --- STEP C: CALCULATE ---
    try:
        mass_buffer = buffer_stock.get_grams_needed(actual_vol, t_alk)
        mass_hardness = hardness_stock.get_grams_needed(actual_vol, t_hard)

        # --- STEP D: OUTPUT ---
        print(f"\nRECIPE FOR: {actual_vol} ({actual_vol.grams_water:.1f} g)")
        print(f"Target: {t_alk} ppm Alkalinity | {t_hard} ppm Hardness")
        print("Coffee: " + str(ratio))
        print("=" * 30)

        print(f"Remove {mass_buffer + mass_hardness:0.1f} g from water")

        if mass_buffer < 5 or mass_hardness < 5:
            # Use drops for small volumes (~0.045 g/drop with angled dropper)
            drops_b = mass_buffer / 0.045
            drops_h = mass_hardness / 0.045
            print(f"Buffer Sol: {mass_buffer:.2f} g (~{drops_b:.0f} drops)")
            print(f"Hardness Sol: {mass_hardness:.2f} g (~{drops_h:.0f} drops)")
        else:
            print(f"Buffer Sol:    {mass_buffer:.2f} g")
            print(f"Hardness Sol:  {mass_hardness:.2f} g")

    except ValueError as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
