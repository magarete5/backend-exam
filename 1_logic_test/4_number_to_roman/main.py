"""
เขียบนโปรแกรมแปลงตัวเลยเป็นตัวเลข roman

[Input]
number: list of numbers

[Output]
roman_text: roman number

[Example 1]
input = 101
output = CI

[Example 2]
input = -1
output = number can not less than 0
"""


# Largest first. The subtractive pairs (CM, CD, XC, XL, IX, IV) are symbols of
# their own, which is what makes a plain greedy loop give the standard form.
SYMBOLS = [
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
]


class Solution:

    def number_to_roman(self, number: int) -> str:
        if number < 0:
            return "number can not less than 0"

        # Roman numerals have no zero, so 0 gives an empty string.
        parts = []
        for value, symbol in SYMBOLS:
            count, number = divmod(number, value)
            parts.append(symbol * count)
        return "".join(parts)
