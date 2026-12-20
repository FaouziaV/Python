from dataclasses import dataclass


@dataclass
class Applicant:
    age: int
    monthly_income: float
    credit_score: int
    debt_to_income: float
    employment_months: int
    requested_amount: float


def validate_input(applicant: Applicant) -> None:
    if applicant.age < 0 or applicant.monthly_income < 0:
        raise ValueError("Age and income cannot be negative")
    if not 300 <= applicant.credit_score <= 850:
        raise ValueError("Credit score must be between 300 and 850")
    if not 0 <= applicant.debt_to_income <= 1:
        raise ValueError("Debt-to-income ratio must be between 0 and 1")
    if applicant.employment_months < 0 or applicant.requested_amount <= 0:
        raise ValueError("Employment months must be non-negative and loan amount positive")


def age_rule(a: Applicant) -> bool:
    return a.age >= 18

def income_rule(a: Applicant) -> bool:
    return a.monthly_income >= 25000

def credit_rule(a: Applicant) -> bool:
    return a.credit_score >= 650

def debt_rule(a: Applicant) -> bool:
    return a.debt_to_income <= 0.40

def employment_rule(a: Applicant) -> bool:
    return a.employment_months >= 6

def amount_rule(a: Applicant) -> bool:
    return a.requested_amount <= a.monthly_income * 60

RULES = {
    "age": age_rule,
    "income": income_rule,
    "credit_score": credit_rule,
    "debt_to_income": debt_rule,
    "employment": employment_rule,
    "loan_amount": amount_rule,
}


def evaluate_loan(applicant: Applicant) -> dict:
    """Validate input, evaluate all six rules and return an auditable result."""
    validate_input(applicant)
    results = {name: rule(applicant) for name, rule in RULES.items()}
    return {"eligible": all(results.values()), "rules": results}
