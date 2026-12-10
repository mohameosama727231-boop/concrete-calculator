"""
Concrete Quantity Calculator
A civil engineering command-line tool to estimate concrete volume 
and raw material quantities (cement, sand, aggregate) for structural elements.
"""

from dataclasses import dataclass
from math import isfinite


MIX_RATIOS = {"M15": (1, 2, 4), "M20": (1, 1.5, 3), "M25": (1, 1, 2)}
DRY_VOLUME_FACTOR = 1.54
CEMENT_DENSITY_KG_M3 = 1440
BAG_MASS_KG = 50


@dataclass
class MaterialResult:
    element: str
    wet_volume_m3: float
    dry_volume_m3: float
    cement_m3: float
    cement_kg: float
    cement_bags: float
    sand_m3: float
    aggregate_m3: float


def get_valid_input(prompt: str) -> float:
    """Prompt user for a positive numeric value, handling invalid inputs gracefully."""
    while True:
        try:
            value = float(input(prompt))
        except ValueError:
            print("❌ Error: Invalid input. Please enter a valid number.")
            continue
        if isfinite(value) and value > 0:
            return value
        print("❌ Error: Please enter a finite number greater than 0.")


def _rectangular_volume(first: float, second: float, third: float) -> float:
    if not all(isfinite(value) and value > 0 for value in (first, second, third)):
        raise ValueError("Dimensions must be finite and positive.")
    volume = first * second * third
    if not isfinite(volume) or volume == 0:
        raise ValueError("Volume is outside the supported numeric range.")
    return volume


def beam_volume(length: float, width: float, depth: float) -> float:
    return _rectangular_volume(length, width, depth)


def column_volume(width: float, breadth: float, height: float) -> float:
    return _rectangular_volume(width, breadth, height)


def slab_volume(length: float, width: float, thickness: float) -> float:
    return _rectangular_volume(length, width, thickness)


def footing_volume(length: float, width: float, depth: float) -> float:
    return _rectangular_volume(length, width, depth)


def calculate_materials(element: str, wet_volume: float, ratio_choice: str) -> MaterialResult:
    if not isfinite(wet_volume) or wet_volume <= 0:
        raise ValueError("Wet volume must be finite and positive.")
    if ratio_choice not in MIX_RATIOS:
        raise ValueError("Invalid mix ratio choice.")

    cement, sand, aggregate = MIX_RATIOS[ratio_choice]
    total = cement + sand + aggregate
    dry_volume = wet_volume * DRY_VOLUME_FACTOR
    cement_m3 = dry_volume * (cement / total)
    sand_m3 = dry_volume * (sand / total)
    aggregate_m3 = dry_volume * (aggregate / total)
    cement_kg = cement_m3 * CEMENT_DENSITY_KG_M3
    if not isfinite(cement_kg):
        raise ValueError("Material estimate is outside the supported numeric range.")
    cement_bags = cement_kg / BAG_MASS_KG

    return MaterialResult(
        element=element,
        wet_volume_m3=round(wet_volume, 3),
        dry_volume_m3=round(dry_volume, 3),
        cement_m3=round(cement_m3, 3),
        cement_kg=round(cement_kg, 2),
        cement_bags=round(cement_bags, 2),
        sand_m3=round(sand_m3, 3),
        aggregate_m3=round(aggregate_m3, 3)
    )


def print_report(res: MaterialResult, mix_name: str):
    print("\n" + "="*50)
    print(f"       CONCRETE QUANTITY ESTIMATION REPORT")
    print("="*50)
    print(f" Structural Element : {res.element}")
    print(f" Concrete Mix Grade : {mix_name}")
    print("-" * 50)
    print(f" Wet Volume (Actual) : {res.wet_volume_m3} m³")
    print(f" Dry Volume (1.54)   : {res.dry_volume_m3} m³")
    print("-" * 50)
    print(f" REQUIRED MATERIALS:")
    print(f"   • Cement   : {res.cement_kg} kg (~{res.cement_bags} bags of 50kg)")
    print(f"   • Sand     : {res.sand_m3} m³")
    print(f"   • Aggregate: {res.aggregate_m3} m³")
    print("="*50 + "\n")


def main():
    print("=== Welcome to Concrete Quantity Calculator ===")
    
    while True:
        print("\nSelect Structural Element:")
        print("1. Beam")
        print("2. Column")
        print("3. Slab")
        print("4. Isolated Footing")
        print("5. Exit")
        
        choice = input("Enter your choice (1-5): ").strip()
        
        if choice == '5':
            print("Exiting application. Goodbye!")
            break
            
        elements = {
            "1": ("Beam", beam_volume, ("length", "width", "depth")),
            "2": ("Column", column_volume, ("width", "breadth", "height")),
            "3": ("Slab", slab_volume, ("length", "width", "thickness")),
            "4": ("Isolated Footing", footing_volume, ("length", "width", "depth")),
        }
        if choice not in elements:
            print("❌ Invalid choice. Please select between 1 and 5.")
            continue
            
        element_name, volume_function, dimensions = elements[choice]
        print(f"\nEnter dimensions for {element_name}:")
        values = [get_valid_input(f"Enter {label} (m): ") for label in dimensions]
        try:
            vol = volume_function(*values)
        except ValueError as error:
            print(f"❌ Calculation Error: {error}")
            continue

        print("\nSelect Concrete Mix Ratio:")
        print("1. M15 (1:2:4) - General use / Footings")
        print("2. M20 (1:1.5:3) - Beams / Columns / Slabs")
        print("3. M25 (1:1:2) - Heavy-duty structural work")
        
        mix_choice = input("Enter mix choice (1-3): ").strip()
        mix_map = {'1': 'M15', '2': 'M20', '3': 'M25'}
        
        if mix_choice not in mix_map:
            print("❌ Invalid mix choice. Defaulting to M20.")
            mix_grade = 'M20'
        else:
            mix_grade = mix_map[mix_choice]

        try:
            result = calculate_materials(element_name, vol, mix_grade)
            print_report(result, mix_grade)
        except ValueError as e:
            print(f"❌ Calculation Error: {e}")


if __name__ == "__main__":
    main()
