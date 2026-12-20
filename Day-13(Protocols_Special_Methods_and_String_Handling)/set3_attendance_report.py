from dataclasses import dataclass
from datetime import date
from typing import ClassVar


class Learner:
    def __init__(self, learner_id: str, name: str):
        if not self.validate_learner_id(learner_id):
            raise ValueError(f"Invalid learner ID: {learner_id}")
        self.learner_id = learner_id.strip().upper()
        self.name = " ".join(name.strip().split())
        if not self.name:
            raise ValueError("Learner name cannot be empty.")

    def __eq__(self, other):
        if not isinstance(other, Learner):
            return NotImplemented
        return self.learner_id == other.learner_id

    def __hash__(self):
        return hash(self.learner_id)

    def __repr__(self):
        return f"Learner(learner_id={self.learner_id!r}, name={self.name!r})"

    @staticmethod
    def validate_learner_id(learner_id: str) -> bool:
        value = learner_id.strip().upper()
        return len(value) == 4 and value[0] == "L" and value[1:].isdigit()

    @classmethod
    def from_dict(cls, data: dict) -> "Learner":
        return cls(data["learner_id"], data["name"])


class Course:
    def __init__(self, course_code: str, title: str):
        self.course_code = course_code.strip().upper()
        self.title = " ".join(title.strip().split())
        if not self.course_code or not self.title:
            raise ValueError("Course code and title are required.")

    def __eq__(self, other):
        if not isinstance(other, Course):
            return NotImplemented
        return self.course_code == other.course_code

    def __hash__(self):
        return hash(self.course_code)

    def __repr__(self):
        return f"Course(course_code={self.course_code!r}, title={self.title!r})"


@dataclass(frozen=True)
class AttendanceRecord:
    learner_id: str
    learner_name: str
    attendance_date: date
    status: str

    def __post_init__(self):
        if not Learner.validate_learner_id(self.learner_id):
            raise ValueError("Invalid learner ID in attendance record.")
        if self.status not in {"P", "A"}:
            raise ValueError("Status must be P (Present) or A (Absent).")


class AttendanceReport:
    TITLE: ClassVar[str] = "TRAINING DEPARTMENT – ATTENDANCE REPORT"

    def __init__(self, records: list[AttendanceRecord]):
        self.records = records

    def format_report(self) -> str:
        width = 76
        title = self.TITLE.center(width)
        heading = (
            "Learner ID".ljust(13)
            + "Learner Name".ljust(22)
            + "Date".ljust(15)
            + "Status".rjust(10)
        )
        lines = [title, "=" * width, heading, "-" * width]
        for record in self.records:
            status = "Present" if record.status == "P" else "Absent"
            lines.append(
                record.learner_id.ljust(13)
                + record.learner_name[:21].ljust(22)
                + record.attendance_date.strftime("%Y-%m-%d").ljust(15)
                + status.rjust(10)
            )
        lines.append("-" * width)

        total = len(self.records)
        present = sum(record.status == "P" for record in self.records)
        percentage = (present / total * 100) if total else 0.0
        lines.append(f"Total records: {total}".ljust(30)
                     + f"Present: {present}".ljust(18)
                     + f"Attendance: {percentage:6.2f}%".rjust(28))
        return "\n".join(lines)


def parse_attendance_lines(lines: list[str]):
    valid_records = []
    malformed_lines = []
    for line_number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line:
            continue
        parts = [part.strip() for part in line.split("|")]
        if len(parts) != 4:
            malformed_lines.append((line_number, raw_line, "Expected 4 pipe-separated fields"))
            continue
        learner_id, name, date_text, status = parts
        try:
            if not Learner.validate_learner_id(learner_id):
                raise ValueError("Invalid learner ID")
            if not name:
                raise ValueError("Learner name is empty")
            parsed_date = date.fromisoformat(date_text)
            if status not in {"P", "A"}:
                raise ValueError("Status must be P or A")
            valid_records.append(
                AttendanceRecord(learner_id.upper(), name, parsed_date, status)
            )
        except ValueError as error:
            malformed_lines.append((line_number, raw_line, str(error)))
    return valid_records, malformed_lines


def main():
    print("LEARNER AND COURSE KEYS")
    learner_a = Learner("L101", "Asha")
    learner_duplicate = Learner("l101", "Asha Kumar")
    learner_b = Learner("L102", "Ravi")
    learner_lookup = {learner_a: "Python batch A", learner_b: "Python batch B"}
    print("Learner equality:", learner_a == learner_duplicate)
    print("Dictionary lookup using equal learner key:", learner_lookup[learner_duplicate])

    python_course = Course("PY101", "Python Programming")
    same_course = Course("py101", "Python Programming - Updated Title")
    course_lookup = {python_course: "Room 1"}
    print("Course equality:", python_course == same_course)
    print("Dictionary lookup using equal course key:", course_lookup[same_course])

    source_lines = [
        "L101|Asha|2024-03-01|P",
        "L102|Ravi|2024-03-01|A",
        "L103|Meena|2024-03-01|P",
        "L10|Wrong ID|2024-03-01|P",
        "L104|Kiran|not-a-date|P",
        "L105|No Status|2024-03-01",
        "L106|Invalid Status|2024-03-01|X",
    ]
    records, malformed = parse_attendance_lines(source_lines)

    print("\nVALIDATED ATTENDANCE REPORT")
    print(AttendanceReport(records).format_report())

    print("\nMALFORMED LINES")
    for line_number, line, reason in malformed:
        print(f"Line {line_number}: {line!r} -> {reason}")

    print("\nFROZEN DATACLASS IMMUTABILITY")
    sample = records[0]
    print(sample)
    try:
        sample.status = "A"
    except (AttributeError, TypeError) as error:
        print("Modification rejected:", type(error).__name__)

    print("\nSTATIC VALIDATION AND CLASSMETHOD CONSTRUCTOR")
    print("L101 valid:", Learner.validate_learner_id("L101"))
    learner_from_dict = Learner.from_dict(
        {"learner_id": "L107", "name": "Nila"}
    )
    print("Created from dictionary:", learner_from_dict)


if __name__ == "__main__":
    main()
