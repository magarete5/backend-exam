"""
Tests for the four logic exercises.

Run from the repository root:

    python -m unittest discover -s 1_logic_test -v
"""

import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).parent


def load_solution(folder: str):
    """Loads `Solution` from a folder whose name is not a valid module name."""
    spec = importlib.util.spec_from_file_location(folder, HERE / folder / "main.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Solution()


def factorial(number: int) -> int:
    result = 1
    for factor in range(2, number + 1):
        result *= factor
    return result


def count_trailing_zeroes(number: int) -> int:
    text = str(number)
    return len(text) - len(text.rstrip("0"))


class FindTailingZeroesTest(unittest.TestCase):
    def setUp(self):
        self.solve = load_solution("1_find_tailing_zero").find_tailing_zeroes

    def test_examples_from_the_exercise(self):
        self.assertEqual(self.solve(7), 1)
        self.assertEqual(self.solve(-10), "number can not be negative")

    def test_small_numbers_have_no_zero(self):
        for number in range(5):
            self.assertEqual(self.solve(number), 0)

    def test_powers_of_five_add_an_extra_zero(self):
        self.assertEqual(self.solve(24), 4)
        self.assertEqual(self.solve(25), 6)
        self.assertEqual(self.solve(125), 31)

    def test_matches_the_real_factorial(self):
        for number in range(200):
            expected = count_trailing_zeroes(factorial(number))
            self.assertEqual(self.solve(number), expected, number)

    def test_large_input_does_not_build_the_factorial(self):
        self.assertEqual(self.solve(10**18), 249999999999999995)


class FindMaxIndexTest(unittest.TestCase):
    def setUp(self):
        self.solve = load_solution("2_index_of_max").find_max_index

    def test_examples_from_the_exercise(self):
        self.assertEqual(self.solve([1, 2, 1, 3, 5, 6, 4]), 5)
        self.assertEqual(self.solve([]), "list can not blank")

    def test_single_item(self):
        self.assertEqual(self.solve([42]), 0)

    def test_first_index_wins_a_tie(self):
        self.assertEqual(self.solve([3, 9, 9, 1]), 1)

    def test_negative_numbers_and_floats(self):
        self.assertEqual(self.solve([-5, -2, -9]), 1)
        self.assertEqual(self.solve([1.5, 1.25, 2.75]), 2)

    def test_does_not_change_the_list(self):
        numbers = [3, 1, 2]
        self.solve(numbers)
        self.assertEqual(numbers, [3, 1, 2])


class NumberToThaiTest(unittest.TestCase):
    def setUp(self):
        self.solve = load_solution("3_number_to_thai").number_to_thai

    def test_examples_from_the_exercise(self):
        self.assertEqual(self.solve(101), "หนึ่งร้อยเอ็ด")
        self.assertEqual(self.solve(-1), "number can not less than 0")

    def test_zero_and_single_digits(self):
        self.assertEqual(self.solve(0), "ศูนย์")
        self.assertEqual(self.solve(1), "หนึ่ง")
        self.assertEqual(self.solve(9), "เก้า")

    def test_tens(self):
        self.assertEqual(self.solve(10), "สิบ")
        self.assertEqual(self.solve(11), "สิบเอ็ด")
        self.assertEqual(self.solve(12), "สิบสอง")
        self.assertEqual(self.solve(20), "ยี่สิบ")
        self.assertEqual(self.solve(21), "ยี่สิบเอ็ด")
        self.assertEqual(self.solve(35), "สามสิบห้า")

    def test_a_final_one_is_read_as_et(self):
        self.assertEqual(self.solve(1001), "หนึ่งพันเอ็ด")
        self.assertEqual(self.solve(1_000_001), "หนึ่งล้านเอ็ด")

    def test_larger_numbers(self):
        self.assertEqual(self.solve(100), "หนึ่งร้อย")
        self.assertEqual(self.solve(2_521), "สองพันห้าร้อยยี่สิบเอ็ด")
        self.assertEqual(self.solve(10_000), "หนึ่งหมื่น")
        self.assertEqual(
            self.solve(999_999), "เก้าแสนเก้าหมื่นเก้าพันเก้าร้อยเก้าสิบเก้า"
        )

    def test_upper_end_of_the_range(self):
        self.assertEqual(self.solve(1_000_000), "หนึ่งล้าน")
        self.assertEqual(
            self.solve(9_876_543), "เก้าล้านแปดแสนเจ็ดหมื่นหกพันห้าร้อยสี่สิบสาม"
        )
        self.assertEqual(self.solve(10_000_000), "สิบล้าน")


class NumberToRomanTest(unittest.TestCase):
    def setUp(self):
        self.solve = load_solution("4_number_to_roman").number_to_roman

    def test_examples_from_the_exercise(self):
        self.assertEqual(self.solve(101), "CI")
        self.assertEqual(self.solve(-1), "number can not less than 0")

    def test_single_symbols(self):
        symbols = {1: "I", 5: "V", 10: "X", 50: "L", 100: "C", 500: "D", 1000: "M"}
        for number, roman in symbols.items():
            self.assertEqual(self.solve(number), roman)

    def test_subtractive_forms(self):
        forms = {4: "IV", 9: "IX", 40: "XL", 90: "XC", 400: "CD", 900: "CM"}
        for number, roman in forms.items():
            self.assertEqual(self.solve(number), roman)

    def test_combined_numbers(self):
        self.assertEqual(self.solve(1994), "MCMXCIV")
        self.assertEqual(self.solve(2024), "MMXXIV")
        self.assertEqual(self.solve(3999), "MMMCMXCIX")

    def test_zero_has_no_numeral(self):
        self.assertEqual(self.solve(0), "")


if __name__ == "__main__":
    unittest.main()
