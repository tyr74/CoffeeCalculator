import json
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from typing import List


# Constants and Chemical Data
@dataclass
class ChemicalConstant:
    name: str
    molar_mass: float
    equivalence_factor: float


EPSOM_SALT = ChemicalConstant(
    name="Epsom Salt (MgSO4·7H20)", molar_mass=246.47, equivalence_factor=1.0
)

BAKING_SODA = ChemicalConstant(
    name="Baking Soda (NaHCO3)", molar_mass=84.007, equivalence_factor=0.5
)


# General Volume Class
class Volume:
    """
    Handles unit conversions and formatting.
    Always converts to Liters for internal calculation.
    """

    _FACTORS = {
        "l": 1.0,
        "ml": 0.001,
        "gal": 3.785411784,
        "oz": 0.0283495231,
    }

    def __init__(self, magnitude: float, unit: str) -> None:
        self.magnitude = magnitude
        self.unit = unit

        if self.unit.lower().strip() not in self._FACTORS:
            raise ValueError(f"Unknown unit: {unit}. Supported: L, mL, gal, oz")

    @property
    def liters(self) -> float:
        """Returns the volume in Liters."""
        return self.magnitude * self._FACTORS[self.unit.lower().strip()]

    @property
    def grams_water(self) -> float:
        """Returns mass of water assuming density ~1g/mL."""
        return self.liters * 1000.0

    @classmethod
    def parse_str(cls, vol: str) -> Volume:
        user = vol.strip().split()
        return cls(float(user[0]), user[1])

    def __str__(self) -> str:
        """Returns the volume formatted in its original unit."""
        match self.unit.strip().lower():
            case "l" | "gal":
                precision = 3
            case "oz":
                precision = 2
            case "ml":
                precision = 1
            case _:
                precision = 1
        return f"{self.magnitude:.{precision}f} {self.unit}"

    def __add__(self, rhs: Volume) -> Volume:
        return Volume(
            (1 / self._FACTORS[self.unit.lower().strip()]) * (self.liters + rhs.liters),
            self.unit,
        )

    def __rmul__(self, lhs: float) -> Volume:
        return Volume(lhs * self.magnitude, self.unit)


# Stock Solution Class
class StockSolution:
    """
    Manages the concentration of a specific chemical solution.
    Calculates its own strength (PPM as CaCO3) automatically based on inputs.
    """

    def __init__(
        self, chemical: ChemicalConstant, solute_mass_g: float, solvent_vol: Volume
    ) -> None:
        self.chemical = chemical
        self.solute_mass_g = solute_mass_g
        self.solvent_vol = solvent_vol
        self.ppm_strength = self._calculate_ppm()

    def _calculate_ppm(self) -> float:
        """
        Derives the concentration (PPM as CaCO3) based on stoichiometry.
        Logic: Mass Solute -> Moles Solute -> Moles CaCO3 -> Mass CaCO3 -> PPM
        """
        # 1. Moles of Solute
        moles_solute = self.solute_mass_g / self.chemical.molar_mass

        # 2. Equivalent Moles of CaCO3
        moles_caco3 = moles_solute * self.chemical.equivalence_factor

        # 3. Mass of Equivalent CaCO3
        mass_caco3_mg = moles_caco3 * 100.087 * 1000

        # 4. Total Mass of Solution (kg)
        # We add solute mass to solvent mass for strict mass balance
        total_mass_kg = (self.solvent_vol.grams_water + self.solute_mass_g) / 1000.0

        return mass_caco3_mg / total_mass_kg

    def get_grams_needed(self, target_water_vol: Volume, target_ppm: float) -> float:
        """
        Calculates how much of this solution (in grams) to add to the target water
        to achieve the target PPM, strictly accounting for dilution
        """
        # Mass Balance Equation:
        # M_added = (Target_PPM * Mass_Water) / (Stock_PPM - Target_PPM)

        water_mass_g = target_water_vol.grams_water

        if self.ppm_strength <= target_ppm:
            raise ValueError(
                f"Stock too weak! Stock is {self.ppm_strength:.0f} ppm, Target is {target_ppm} ppm."
            )

        required_mass_g = (target_ppm * water_mass_g) / (self.ppm_strength - target_ppm)
        return required_mass_g


@dataclass
class WaterProfile:
    name: str
    buffer: int
    hardness: int

    def __str__(self) -> str:
        return f"{self.name} ({self.hardness} Hard / {self.buffer} Alk)"


class ProfileRegistry:
    def __init__(self):
        self._profiles: List[WaterProfile] = []

    def add(self, profile: WaterProfile):
        """
        Add or update a configuration.
        """
        self._profiles.append(profile)

    def get(self, index: int) -> WaterProfile:
        """
        Access profile by index
        """
        return self._profiles[index]

    def save_to_file(self, filepath: str):
        """
        serializes all profiles to a single json file.
        """
        data_to_save = [asdict(profile) for profile in self._profiles]

        with open(filepath, "w") as f:
            json.dump(data_to_save, f, indent=4)
        print(f"saved {len(self._profiles)} configs to {filepath}")

    @classmethod
    def load_from_file(cls, filepath: str) -> "ProfileRegistry":
        """
        Factory method to create a registry from a JSON file.
        """
        registry = cls()
        try:
            with open(filepath, "r") as f:
                raw_data = json.load(f)

            for profile_data in raw_data:
                registry.add(WaterProfile(**profile_data))
        except FileNotFoundError:
            print("File not found. Starting with empty registry.")

        return registry

    def __iter__(self):
        return iter(self._profiles)

    def __getitem__(self, index) -> WaterProfile:
        return self._profiles[index]

    def __len__(self) -> int:
        return len(self._profiles)


class BrewMethod(ABC):
    name: str

    def __init__(self, target_vol: Volume, coffee_dose: float):
        self.target_vol = target_vol
        self.coffee_dose = coffee_dose

    @classmethod
    def from_liter_water(cls, target_vol: Volume, ratio: float) -> BrewMethod:
        dose = ratio * (1000 * target_vol.liters) / (1000 - 2 * ratio)

        return cls(target_vol, dose)

    @classmethod
    def from_coffee_dose(cls, coffee_dose: float, ratio: float) -> BrewMethod:
        target_vol = Volume(coffee_dose * (1000 / ratio - 2), "mL")

        return cls(target_vol, coffee_dose)

    @property
    @abstractmethod
    def input_water(self) -> Volume:
        pass

    @property
    @abstractmethod
    def grams_ice(self) -> float:
        pass


class HotPourOver(BrewMethod):
    name = "Hot V60"

    @property
    def input_water(self) -> Volume:
        return self.target_vol + Volume(self.coffee_dose * 2, "mL")

    @property
    def grams_ice(self) -> float:
        return 0


class IcedPourOver(BrewMethod):
    name = "Japanese Iced V60"

    @property
    def input_water(self) -> Volume:
        return (2 / 3) * self.target_vol + Volume(self.coffee_dose * 2, "mL")

    @property
    def grams_ice(self) -> float:
        return (1 / 3) * 1000 * self.target_vol.liters


class BrewRatio:
    def __init__(self, g_L: float):
        self.g_L = g_L

    @classmethod
    def parse_str(cls, input: str) -> BrewRatio:
        if ":" in input:
            coffee, water = input.strip().split(":")
            return cls(float(coffee) / float(water) * 1000)
        else:
            return cls(float(input.strip().split()[0]))

    def __str__(self) -> str:
        if abs((1000 / self.g_L) - round((1000 / self.g_L))) < 0.1:
            precision = 0
        else:
            precision = 1
        return f"{self.g_L:.1f} g/L (1:{1000 / self.g_L:.{precision}f})"
