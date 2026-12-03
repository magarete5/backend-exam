"""
เขียบนโปรแกรมแปลงตัวเลยเป็นคำอ่านภาษาไทย

[Input]
number: positive number rang from 0 to 10_000_000

[Output]
num_text: string of thai number call

[Example 1]
input = 101
output = หนึ่งร้อยเอ็ด

[Example 2]
input = -1
output = number can not less than 0
"""


DIGITS = ["", "หนึ่ง", "สอง", "สาม", "สี่", "ห้า", "หก", "เจ็ด", "แปด", "เก้า"]
# Place names of the six digits below a million, from the units up.
PLACES = ["", "สิบ", "ร้อย", "พัน", "หมื่น", "แสน"]
MILLION = 1_000_000


class Solution:

    def number_to_thai(self, number: int) -> str:
        if number < 0:
            return "number can not less than 0"
        if number == 0:
            return "ศูนย์"
        return self._read(number)

    def _read(self, number: int) -> str:
        """Reads a positive number. Thai repeats "ล้าน" for every six digits."""
        millions, rest = divmod(number, MILLION)
        if millions == 0:
            return self._read_below_million(rest, has_higher_digits=False)
        return (
            self._read(millions)
            + "ล้าน"
            + self._read_below_million(rest, has_higher_digits=True)
        )

    def _read_below_million(self, number: int, has_higher_digits: bool) -> str:
        words = []
        for place in range(len(PLACES) - 1, -1, -1):
            digit = number // 10**place % 10
            if digit == 0:
                continue

            if place == 0 and digit == 1 and (has_higher_digits or number > 1):
                # A final 1 after anything else is "เอ็ด": 11, 101, 1,000,001.
                words.append("เอ็ด")
            elif place == 1 and digit == 1:
                # 10 is "สิบ", not "หนึ่งสิบ".
                words.append("สิบ")
            elif place == 1 and digit == 2:
                # 20 is "ยี่สิบ", not "สองสิบ".
                words.append("ยี่สิบ")
            else:
                words.append(DIGITS[digit] + PLACES[place])
        return "".join(words)
