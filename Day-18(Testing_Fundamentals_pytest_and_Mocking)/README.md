# Hexaware Day 18 – Testing Fundamentals, pytest and Mocking

This project contains complete solutions for all three Day 18 assignment sets, including source code, pytest test suites, test-design tables, mocked dependency tests, defect reproduction, before/after evidence, coverage output and this single README.

## Project structure

```text
Hexaware_Day18_Assignment_Sets_1_2_3/
├── Set1_Loan_Rules_Test_Suite/
│   ├── loan_rules.py
│   ├── __init__.py
│   └── test_loan_rules.py
├── Set2_Booking_Service_Mocked_DAO/
│   ├── service.py
│   ├── __init__.py
│   └── test_booking_service.py
├── Set3_Defect_Reproduction_and_Fix/
│   ├── engine.py
│   ├── __init__.py
│   ├── test_discount_engine.py
│   ├── reproduce_defect.py
│   
└── README.md
```

Each Set folder contains only that set's implementation and test file. The single README at the root explains all three sets and their deliverables.

## 1. Setup and run

Python 3.10 or later is recommended.

```bash
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
```

Run all tests from the project root (pytest discovers the three test files):

```bash
py -m pytest -v
```

Run all tests with coverage for all three business modules:

```bash
py -m pytest -v --cov=loan_app --cov=booking_app --cov=discount_app --cov-report=term-missing --cov-report=html
```



Run the defect demonstration separately:

```bash
py reproduce_defect.py
```

---

# Set 1 – Loan Rules Test Suite

## Business rules implemented

The loan module has six independently testable rules. These thresholds are sample business assumptions for this assignment and can be changed to match a bank's actual policy.

| Rule | Positive case | Negative case | Boundary case | Edge/invalid case |
|---|---|---|---|---|
| Minimum age | 25 years | 17 years | 18 years | Negative age rejected |
| Monthly income | ₹30,000 | ₹24,999 | ₹25,000 | Negative income rejected |
| Credit score | 720 | 649 | 650 | 299 and 851 rejected |
| Debt-to-income | 0.25 | 0.41 | 0.40 | Values outside 0–1 rejected |
| Employment | 12 months | 5 months | 6 months | Negative months rejected |
| Loan amount | Within 60 × monthly income | Above the limit | Exactly at the limit | Zero/negative amount rejected |

`Applicant` is a dataclass. `validate_input()` checks malformed input before the business rules are evaluated. `evaluate_loan()` returns an overall eligibility flag and the result of each individual rule.

## Test design and pytest features

- More than 15 test cases are created using `@pytest.mark.parametrize`.
- Positive, negative, boundary, invalid-input and credit-score band tests are included.
- `applicant_template` is a module-scoped fixture. It creates a reusable baseline applicant once for the module.
- `eligible_applicant` is a function-scoped fixture. It returns a fresh copy for every test, preventing mutations in one test from affecting another.
- `smoke` and `regression` markers group tests by purpose.
- One external credit-bureau integration example is conditionally skipped when `CREDIT_BUREAU_SANDBOX` is not configured.

## Coverage

The measured `loan_app` business module reaches 100% statement coverage in the included run. Coverage indicates which code statements were executed; it does not prove that requirements are complete, assertions are correct, combinations are exhaustive, or the software is defect-free. Tests still need good assertions, meaningful boundary cases, integration checks and review.

---

# Set 2 – Booking Service with a Mocked DAO

## Design

`BookingService` depends on two collaborators:

1. `BookingDAO` – represented by a mock in tests; it checks seat availability and saves a booking.
2. `PaymentGateway` – represented by a mock in tests; it charges the customer.

No real database or payment provider is needed to run the tests.

## Mocking coverage

| Scenario | Mock setup | Expected behaviour |
|---|---|---|
| Successful booking | `return_value` for seat, payment and save | Confirmed booking |
| Seat unavailable | DAO returns `False` | `SeatUnavailable`; payment not called |
| Payment provider exception | `side_effect` raises an exception | `PaymentFailed`; booking not saved |
| Payment declined | Gateway returns `None` | `PaymentFailed`; booking not saved |
| Database save failure | DAO `save.side_effect` raises | `DatabaseFailure` |
| Invalid amount | Parameterized zero and negative values | `ValueError`; dependencies not called |
| Booking outside hours | Patched `datetime.now()` | Booking rejected before DAO/payment |
| Seat rule parameterization | Available `True` and `False` | Correct success/failure path |

The suite uses both `Mock` and `MagicMock`, `return_value`, `side_effect`, `assert_called_once_with()` and `assert_not_called()`. The time-dependent booking window is controlled with `unittest.mock.patch`, so tests do not depend on the real clock.

## Why mock dependencies?

Unit tests should isolate the booking business logic. A real payment gateway introduces network delays, credentials, transaction costs and unpredictable failures. A real database makes tests slower and dependent on external setup. Mocks let the test verify the service's decisions and interactions deterministically. Separate integration tests can later verify the real adapters.

---

# Set 3 – Defect Reproduction and Fix

## Defect description

The support team reported that the coupon discount was deducted twice when a coupon and a loyalty reward were used together.

Example order:

- Subtotal: ₹1,000
- Coupon discount: 10%
- Loyalty discount: 5%
- Correct combined sequential discount: 14.5%
- Correct payable amount: ₹855

The original defective calculation deducted ₹100 coupon discount, ₹50 loyalty discount and then deducted the ₹100 coupon discount again. It returned ₹750 instead of ₹855.

## Before and after

Run:

```bash
py reproduce_defect.py
```

Expected output:

```text
Expected total: 855.00
Before fix (defective): 750.00
After fix: 855.00
Before-fix regression assertion: FAIL
After-fix regression assertion: PASS
```

The original defective implementation is retained as `legacy_buggy_total()` only to reproduce and explain the reported issue. The production function `calculate_total()` applies each discount once, calculates the combined sequential rate, and caps the total discount at 30%.

## Test coverage

- Regression test for the coupon-plus-loyalty combination.
- Boundary tests for no discount, coupon only, loyalty only, zero subtotal and discount-cap behaviour.
- Invalid subtotal and invalid discount-rate tests using `pytest.raises`.
- An autouse fixture resets shared campaign state before and after each test.
- A test changes the shared campaign cap and confirms the configured value is used.

### Why reset shared state?

Tests should be independent and repeatable. Without resetting shared mutable state, one test can change a campaign setting and silently affect another test. The autouse fixture restores the default cap for every test, regardless of test execution order.

---

## Manual testing versus automated testing

| Manual testing | Automated testing |
|---|---|
| A person executes steps and observes results | A test script executes predefined steps and assertions |
| Useful for exploratory testing, usability and visual behaviour | Useful for repeatable regression, boundary and data-driven tests |
| Can discover unexpected behaviour through exploration | Quickly repeats the same checks after code changes |
| Slower and harder to repeat consistently | Fast, consistent and suitable for CI pipelines |
| Depends on tester execution and notes | Depends on test quality and maintained assertions |

Both approaches are complementary. Automated tests are excellent for repeatable checks, while manual exploratory testing can find usability issues and scenarios that were not anticipated when tests were written.

## Where performance testing fits

Performance testing is appropriate when response time, throughput, concurrency or resource usage matters. For example, a booking service can be tested with many simultaneous users attempting to reserve seats. Load testing checks expected traffic, stress testing explores beyond expected capacity, and endurance testing checks stability over a longer period. These are not replacements for unit tests; they are separate non-functional tests and should use a controlled test environment.

