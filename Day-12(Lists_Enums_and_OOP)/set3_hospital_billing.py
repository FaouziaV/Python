from abc import ABC, abstractmethod
from enum import Enum


class VisitType(Enum):
    OUTPATIENT = "Outpatient"
    INPATIENT = "Inpatient"
    EMERGENCY = "Emergency"


class Patient:
    def __init__(self, patient_id, name):
        if not str(patient_id).strip() or not name.strip():
            raise ValueError("Patient ID and name are required.")
        self._patient_id = str(patient_id)
        self.name = name

    @property
    def patient_id(self):
        """Read-only patient identifier."""
        return self._patient_id


class Doctor:
    def __init__(self, doctor_id, name, department):
        self.doctor_id = doctor_id
        self.name = name
        self.department = department


class Visit(ABC):
    def __init__(self, patient, doctor, visit_date):
        self.patient = patient
        self.doctor = doctor
        self.visit_date = visit_date

    @property
    @abstractmethod
    def visit_type(self):
        pass

    @abstractmethod
    def calculate_bill(self):
        pass


class OutPatientVisit(Visit):
    visit_type = VisitType.OUTPATIENT

    def __init__(self, patient, doctor, visit_date, consultation_fee=600):
        super().__init__(patient, doctor, visit_date)
        self.consultation_fee = consultation_fee

    def calculate_bill(self):
        return self.consultation_fee


class InPatientVisit(Visit):
    visit_type = VisitType.INPATIENT

    def __init__(self, patient, doctor, visit_date, days, per_day_charge=2500):
        super().__init__(patient, doctor, visit_date)
        if days <= 0:
            raise ValueError("Inpatient days must be positive.")
        self.days = days
        self.per_day_charge = per_day_charge

    def calculate_bill(self):
        return self.days * self.per_day_charge


class EmergencyVisit(Visit):
    visit_type = VisitType.EMERGENCY

    def __init__(self, patient, doctor, visit_date, base_fee=1000, surcharge=1500):
        super().__init__(patient, doctor, visit_date)
        self.base_fee = base_fee
        self.surcharge = surcharge

    def calculate_bill(self):
        return self.base_fee + self.surcharge


class Hospital:
    def __init__(self):
        self.visits = []

    def add_visit(self, visit):
        self.visits.append(visit)

    def print_bill_summary(self):
        print("HOSPITAL BILL SUMMARY")
        print("-" * 72)
        for visit in self.visits: 
            print(
                f"{visit.patient.name:<12} "
                f"{visit.visit_type.value:<12} "
                f"{visit.doctor.name:<12} "
                f"Rs. {visit.calculate_bill():,.2f}"
            )

    def department_monthly_totals(self):
        departments = ["Cardiology", "Orthopedics", "Neurology"]
        months = ["October", "November", "December"]
        totals = [
            [12000, 15000, 14000],
            [9000, 11000, 13000],
            [16000, 14500, 17000],
        ]
        print("\nDEPARTMENT-WISE MONTHLY TOTALS")
        for department, row in zip(departments, totals):
            print(f"{department}: " + ", ".join(
                f"{month} Rs. {amount:,.2f}" for month, amount in zip(months, row)
            ))
            print(f"  Department total: Rs. {sum(row):,.2f}")

        for index, month in enumerate(months):
            column_total = sum(row[index] for row in totals)
            print(f"{month} overall total: Rs. {column_total:,.2f}")


if __name__ == "__main__":
    doctor1 = Doctor("D01", "Dr. Meera", "Cardiology")
    doctor2 = Doctor("D02", "Dr. Arun", "Orthopedics")
    doctor3 = Doctor("D03", "Dr. Nisha", "Neurology")

    patient1 = Patient("P101", "Kavin")
    patient2 = Patient("P102", "Divya")
    patient3 = Patient("P103", "Ravi")

    hospital = Hospital()
    hospital.add_visit(OutPatientVisit(patient1, doctor1, "2026-12-01"))
    hospital.add_visit(InPatientVisit(patient2, doctor2, "2026-12-03", days=4))
    hospital.add_visit(EmergencyVisit(patient3, doctor3, "2026-12-05"))

    hospital.print_bill_summary()
    hospital.department_monthly_totals()

