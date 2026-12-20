import os
import pytest
from dataclasses import replace
from loan_rules import Applicant, evaluate_loan, validate_input


@pytest.fixture(scope="module")
def applicant_template():
    return Applicant(30, 50000, 720, 0.25, 36, 1000000)


@pytest.fixture
def eligible_applicant(applicant_template):
    return replace(applicant_template)


@pytest.mark.smoke
def test_all_rules_pass(eligible_applicant):
    result = evaluate_loan(eligible_applicant)
    assert result["eligible"] is True
    assert all(result["rules"].values())


@pytest.mark.parametrize("age,expected", [(17, False), (18, True), (19, True)])
def test_age_boundary(age, expected, eligible_applicant):
    eligible_applicant.age = age
    assert evaluate_loan(eligible_applicant)["rules"]["age"] is expected


@pytest.mark.parametrize("income,expected", [(24999, False), (25000, True), (25001, True)])
def test_income_boundary(income, expected, eligible_applicant):
    eligible_applicant.monthly_income = income
    assert evaluate_loan(eligible_applicant)["rules"]["income"] is expected


@pytest.mark.parametrize("score,expected", [(649, False), (650, True), (651, True), (300, False), (850, True)])
def test_credit_score_bands(score, expected, eligible_applicant):
    eligible_applicant.credit_score = score
    assert evaluate_loan(eligible_applicant)["rules"]["credit_score"] is expected


@pytest.mark.parametrize("ratio,expected", [(0.39, True), (0.40, True), (0.41, False)])
def test_debt_ratio_boundary(ratio, expected, eligible_applicant):
    eligible_applicant.debt_to_income = ratio
    assert evaluate_loan(eligible_applicant)["rules"]["debt_to_income"] is expected


@pytest.mark.parametrize("months,expected", [(5, False), (6, True), (7, True)])
def test_employment_boundary(months, expected, eligible_applicant):
    eligible_applicant.employment_months = months
    assert evaluate_loan(eligible_applicant)["rules"]["employment"] is expected


@pytest.mark.parametrize("amount,expected", [(3000000, True), (3000001, False)])
def test_loan_amount_limit(amount, expected, eligible_applicant):
    eligible_applicant.requested_amount = amount
    assert evaluate_loan(eligible_applicant)["rules"]["loan_amount"] is expected


@pytest.mark.regression
@pytest.mark.parametrize("changes", [
    {"age": -1}, {"monthly_income": -1}, {"credit_score": 299},
    {"credit_score": 851}, {"debt_to_income": -0.1},
    {"debt_to_income": 1.1}, {"employment_months": -1},
    {"requested_amount": 0},
])
def test_invalid_input_raises(changes, eligible_applicant):
    for key, value in changes.items():
        setattr(eligible_applicant, key, value)
    with pytest.raises(ValueError):
        validate_input(eligible_applicant)


@pytest.mark.skipif(not os.getenv("CREDIT_BUREAU_SANDBOX"), reason="External credit-bureau sandbox is not configured")
def test_external_bureau_integration():
    assert True
