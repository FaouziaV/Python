# Set 1 – Test cases

| Applicant | Age | Income | EMI | Score | Job | Existing loans | Expected |
|---|---:|---:|---:|---:|---|---:|---|
| Aarav | 28 | 60000 | 12000 | 820 | salaried | 1 | Approved |
| Diya | 35 | 50000 | 26000 | 780 | salaried | 2 | Rejected: EMI too high |
| Kabir | 19 | 45000 | 5000 | 760 | salaried | 0 | Rejected: age |
| Meera | 42 | 80000 | 20000 | 720 | self-employed | 1 | Approved |
| Ishaan | 31 | 0 | 0 | 800 | salaried | 0 | Invalid income |
| Anaya | 50 | 90000 | 25000 | 680 | salaried | 1 | Approved |
| Vihaan | 29 | 70000 | 15000 | 790 | contract | 0 | Rejected: job type |
| Sara | 61 | 65000 | 10000 | 810 | salaried | 0 | Rejected: age |
| Rohan | 38 | 75000 | 18000 | 850 | self-employed | 1 | Approved, but daily limit stops before this row |
| Tara | 26 | 55000 | 10000 | 740 | salaried | 1 | Not reached after daily limit |

## Rules assumed
- Age: 21–60.
- EMI/income must not exceed 50%.
- Credit score must be at least 650.
- Employment must be salaried or self-employed.
- Self-employed applicants need a score of at least 700.
- Maximum two existing loans.
- Maximum three approvals per day.
- Score bands: 800+, 750–799, 700–749, 650–699, below 650.
- Interest rates are illustrative: 8.5%, 9.5%, 11%, 13.5%, and 0% for Poor.
