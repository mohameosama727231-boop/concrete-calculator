import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from main import beam_volume, calculate_materials, column_volume, footing_volume, main, slab_volume


class VolumeTests(unittest.TestCase):
    def test_rectangular_elements(self):
        cases = (
            (beam_volume, (2, 0.3, 0.5), 0.3),
            (column_volume, (0.4, 0.4, 3), 0.48),
            (slab_volume, (5, 4, 0.15), 3),
            (footing_volume, (2, 2, 0.5), 2),
        )
        for function, dimensions, expected in cases:
            with self.subTest(element=function.__name__):
                self.assertAlmostEqual(function(*dimensions), expected)
                for index in range(3):
                    for invalid in (0, -1, float("nan"), float("inf")):
                        values = list(dimensions)
                        values[index] = invalid
                        with self.assertRaises(ValueError):
                            function(*values)

    def test_unrepresentable_volume(self):
        for value in (1e308, 1e-300):
            with self.subTest(value=value), self.assertRaises(ValueError):
                beam_volume(value, value, value)

    def test_material_breakdown(self):
        for grade, expected in (
            ("M15", (2.2, 4.4, 8.8, 3168, 63.36)),
            ("M20", (2.8, 4.2, 8.4, 4032, 80.64)),
            ("M25", (3.85, 3.85, 7.7, 5544, 110.88)),
        ):
            with self.subTest(grade=grade):
                result = calculate_materials("Beam", 10, grade)
                self.assertEqual((result.element, result.wet_volume_m3, result.dry_volume_m3),
                                 ("Beam", 10, 15.4))
                self.assertEqual((result.cement_m3, result.sand_m3, result.aggregate_m3,
                                  result.cement_kg, result.cement_bags), expected)

    def test_invalid_material_inputs(self):
        for volume in (0, -5, float("nan"), float("inf"), 1e308):
            with self.subTest(volume=volume), self.assertRaises(ValueError):
                calculate_materials("Beam", volume, "M20")
        with self.assertRaises(ValueError):
            calculate_materials("Beam", 5, "INVALID")

    def test_menu_recovers_and_prints_estimate(self):
        entries = ["9", "1", "bad", "0", "nan", "inf", "2", "0.3", "0.5", "9", "5"]
        output = StringIO()
        with patch("builtins.input", side_effect=entries), redirect_stdout(output):
            main()
        for expected in ("Invalid choice", "Defaulting to M20", "0.3 m³", "Goodbye"):
            self.assertIn(expected, output.getvalue())
