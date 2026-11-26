# Set 2 – Boundary test values

Illustrative slab rates:
- 0–100: Rs. 1.50 per unit
- 101–200: Rs. 2.50 per additional unit
- 201–400: Rs. 4.00 per additional unit
- Above 400: Rs. 6.00 per additional unit

| Units | Expected energy charge |
|---:|---:|
| 100 | Rs. 150.00 |
| 101 | Rs. 152.50 |
| 200 | Rs. 400.00 |
| 201 | Rs. 404.00 |
| 400 | Rs. 1,200.00 |
| 401 | Rs. 1,206.00 |

Fixed charges: Domestic Rs. 50, Commercial Rs. 150, Industrial Rs. 500.
Late surcharge: 5% when late and not online.
Online rebate: 2% when paid online.

The program prints a sample bill and a 12-month statement. It then accepts readings until `q` is entered. Negative or non-numeric readings are rejected.
