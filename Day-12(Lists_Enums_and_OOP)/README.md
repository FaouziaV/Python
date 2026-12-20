# Hexaware Day 12 Assignment – Lists, Enums and OOP

This folder contains complete Python solutions for all three assignment sets.

## Files

| File | Assignment |
|---|---|
| `set1_insurance.py` | Set 1 – Insurance Policy Hierarchy |
| `set2_vehicle_rental.py` | Set 2 – Vehicle Rental System |
| `set3_hospital_billing.py` | Set 3 – Hospital Billing |
| `README.md` | Instructions, concepts and design notes for all sets |

No third-party packages are required. Python 3.9+ is recommended.

## How to run

Open a terminal in this folder and run each file separately:

```bash
python set1_insurance.py
python set2_vehicle_rental.py
python set3_hospital_billing.py
```

On Windows, `py` can be used instead of `python`:

```bash
py set1_insurance.py
py set2_vehicle_rental.py
py set3_hospital_billing.py
```

## Set 1 – Insurance Policy Hierarchy

### Implemented requirements

1. `PolicyStatus` enum contains `DRAFT`, `ACTIVE`, `LAPSED` and `CANCELLED`.
2. `Policy` is an abstract base class. Its `calculate_premium()` method must be implemented by subclasses.
3. `MotorPolicy`, `HealthPolicy` and `TravelPolicy` implement different premium calculations.
4. The policy number is protected through a property. Empty values are rejected.
5. A list containing eight policy objects is processed using one loop. Each object's own `calculate_premium()` implementation is called (runtime polymorphism).
6. A two-dimensional list stores monthly collections by region. `sum(row)` calculates row totals and a column-wise loop calculates month totals.
7. `HomePolicy` is added as another subclass without changing the existing policy classes.

### Sample premium rules used

- Motor: vehicle value × risk factor.
- Health: base premium + Rs. 100 for each year of age above 30.
- Travel: number of travel days × daily rate.
- Home: property value × insurance rate.

These are demonstration rules because the assignment does not provide exact business rates.

### Open/Closed Principle

The `Policy` abstraction is open for extension but closed for modification. A new policy type such as `HomePolicy` can be introduced by extending `Policy` and implementing `calculate_premium()`. The reporting loop does not need to be changed.

## Set 2 – Vehicle Rental System

### Implemented requirements

1. `VehicleType` enum defines `CAR`, `BIKE` and `VAN`.
2. `Vehicle` is abstract and declares `daily_rate()` and `late_fee()`.
3. `Car`, `Bike` and `Van` provide their own daily rates and late-fee rules.
4. `registration_number` and `mileage` use properties for validation.
5. `Rental` has a `Vehicle` and a `Customer`; this is composition (HAS-A).
6. `RentalService` stores rentals in a list and calculates total revenue using one loop across all vehicle types.
7. The responsibilities of a large/god class are split into `RentalService`, `BillingService` and `ReportPrinter`.

### Sample rates used

| Vehicle | Daily rate | Late fee per day |
|---|---:|---:|
| Car | Rs. 2,500 | Rs. 500 |
| Bike | Rs. 700 | Rs. 150 |
| Van | Rs. 3,500 | Rs. 700 |

The assignment does not specify exact rates, so these are sample values and can be changed in the respective subclasses.

### Composition versus inheritance

Inheritance models an IS-A relationship: a `Car` is a `Vehicle`. Composition models a HAS-A relationship: a `Rental` has a `Vehicle` and a `Customer`. A rental is not a kind of vehicle or customer, so composition is the correct choice.

### God class refactoring

A god class handles too many unrelated responsibilities. Here they are separated:

- `RentalService`: stores rentals and calculates revenue.
- `BillingService`: prepares bill text and amount details.
- `ReportPrinter`: displays the prepared bill.

This follows the Single Responsibility Principle. Each class has one main reason to change.

## Set 3 – Hospital Billing

### Implemented requirements

1. `VisitType` enum defines `OUTPATIENT`, `INPATIENT` and `EMERGENCY`.
2. `Visit` is an abstract base class with `calculate_bill()`.
3. `OutPatientVisit`, `InPatientVisit` and `EmergencyVisit` implement their own billing rules.
4. `Patient.patient_id` is a read-only property.
5. `Visit` has a `Patient` and a `Doctor`. This is composition.
6. The hospital stores visits in a list and prints bills using one polymorphic loop.
7. A nested list stores monthly totals for each department. Row totals and column totals are calculated.

### Sample billing rules used

- Outpatient: fixed consultation fee of Rs. 600.
- Inpatient: number of days × Rs. 2,500 per day.
- Emergency: base fee of Rs. 1,000 + surcharge of Rs. 1,500.

These are demonstration amounts because the assignment does not provide exact charges.

### Inheritance used incorrectly and composition-based alternative

An incorrect design would make `Patient` inherit from `Doctor`, or make `Doctor` inherit from `Patient`, because a patient is not a doctor and a doctor is not a patient. They are separate entities.

The correct design is for a `Visit` object to contain references to one `Patient` and one `Doctor`. This represents the real-world relationship clearly and avoids inheriting unrelated properties and methods.

## OOP concepts demonstrated

- **Class and object:** classes define the structure; objects represent individual policies, vehicles, rentals, patients, doctors and visits.
- **Enum:** provides a fixed set of named values for statuses and types.
- **Abstraction:** abstract base classes define methods that concrete subclasses must implement.
- **Encapsulation:** properties validate or control access to object data.
- **Inheritance:** concrete policy, vehicle and visit classes reuse and specialize their abstract parent classes.
- **Polymorphism:** a common loop calls overridden methods without checking each concrete class.
- **Composition:** larger objects contain and work with other objects.
- **Lists and nested lists:** store collections and tabular monthly totals.

## Notes

- The rates and sample monthly collection figures are illustrative, not values supplied in the assignment.
- All programs use only Python's standard library.
- Each file is independently executable.
