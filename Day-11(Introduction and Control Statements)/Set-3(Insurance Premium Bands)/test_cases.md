# Set 3 – Test cases and edge cases

The program contains eight applicants. The seventh applicant is 17 years old, so the program displays an ineligible message and stops the batch using `break`. The loop `else` message is displayed only if all applicants are valid.

Illustrative BMI loading:
- Underweight (below 18.5): 3%
- Normal (18.5 to below 25): 0%
- Overweight (25 to below 30): 10%
- Obese (30 and above): 20%
- Smoker: additional 25%

Illustrative base premium:
- Age 18–30: Rs. 5,000
- Age 31–45: Rs. 7,000
- Age 46–60: Rs. 10,000
- Term 1–10 years: base premium × 1.00
- Term 11–20 years: base premium × 1.15
- Term 21–30 years: base premium × 1.30

## Type conversion
- `int("25")` works and returns 25.
- `int("abc")` raises `ValueError`.
- `int("")` raises `ValueError`.
The program handles these errors with `try/except`, so it does not stop unexpectedly.
