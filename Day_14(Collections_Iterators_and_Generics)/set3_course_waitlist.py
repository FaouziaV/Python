from collections import deque
from dataclasses import dataclass
from functools import total_ordering
from typing import Iterator


@dataclass(frozen=True)
class Learner:
    learner_id: str
    name: str
    course: str
    score: float
    completed_courses: frozenset[str]


@total_ordering
@dataclass(frozen=True)
class RankedLearner:

    course: str
    score: float
    name: str
    learner_id: str

    def _key(self):
        return (self.course.casefold(), -self.score, self.name.casefold(), self.learner_id)

    def __eq__(self, other):
        if not isinstance(other, RankedLearner):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other):
        if not isinstance(other, RankedLearner):
            return NotImplemented
        return self._key() < other._key()


class CourseWaitlist:

    def __init__(self, course: str, capacity: int):
        self.course = course
        self.capacity = capacity
        self.enrolled: list[Learner] = []
        self.waitlist: deque[Learner] = deque()

    def register(self, learner: Learner):
        if any(existing.learner_id == learner.learner_id
               for existing in self.enrolled + list(self.waitlist)):
            return "duplicate"
        if len(self.enrolled) < self.capacity:
            self.enrolled.append(learner)
            return "enrolled"
        self.waitlist.append(learner)
        return "waitlisted"

    def drop(self, learner_id: str):
        for index, learner in enumerate(self.enrolled):
            if learner.learner_id == learner_id:
                self.enrolled.pop(index)
                promoted = self.waitlist.popleft() if self.waitlist else None
                if promoted is not None:
                    self.enrolled.append(promoted)
                return promoted
        return None


def deduplicate_registrations(learners):
    unique = {}
    for learner in learners:
        unique.setdefault(learner.learner_id, learner)
    return list(unique.values()), len(learners) - len(unique)


def batch_generator(learners, batch_size: int) -> Iterator[list[Learner]]:
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    iterator = iter(learners)
    while True:
        batch = []
        try:
            for _ in range(batch_size):
                batch.append(next(iterator))
        except StopIteration:
            pass
        if not batch:
            return
        yield batch


def sample_learners():
    required_python = frozenset({"Python Basics", "Programming Logic"})
    required_data = frozenset({"Python Basics", "SQL Basics"})
    return [
        Learner("L101", "Asha", "Python", 91, required_python | {"Git"}),
        Learner("L102", "Ravi", "Python", 84, {"Python Basics"}),
        Learner("L103", "Meena", "Data Science", 95, required_data | {"Statistics"}),
        Learner("L104", "Kiran", "Python", 88, required_python),
        Learner("L105", "Nila", "Data Science", 89, required_data),
        Learner("L106", "Arun", "Python", 91, required_python),
        Learner("L107", "Divya", "Data Science", 93, {"Python Basics"}),
        Learner("L108", "Hari", "Python", 79, required_python),
        Learner("L109", "Sara", "Data Science", 86, required_data),
        Learner("L110", "Vijay", "Python", 87, required_python),
        Learner("L101", "Asha Duplicate", "Python", 91, required_python),
    ]


def main():
    learners = sample_learners()
    print("COURSE WAITLIST")
    waitlist = CourseWaitlist("Python", capacity=3)
    python_learners = [learner for learner in learners if learner.course == "Python"]

    print("\n1) FIFO waitlist using deque:")
    for learner in python_learners:
        print(f"   {learner.learner_id} {learner.name}: {waitlist.register(learner)}")
    print("   Enrolled:", [learner.name for learner in waitlist.enrolled])
    print("   Waitlist:", [learner.name for learner in waitlist.waitlist])
    promoted = waitlist.drop("L102")
    print("   After L102 drops, promoted:", promoted.name if promoted else "None")
    print("   Enrolled now:", [learner.name for learner in waitlist.enrolled])

    unique, removed_count = deduplicate_registrations(learners)
    print(f"\n2) Duplicate registrations removed: {removed_count}")
    print(f"   Unique registrations: {len(unique)}")

    print("\n3) Final roster sorted by course, score DESC, name:")
    key_sorted = sorted(
        unique,
        key=lambda learner: (
            learner.course.casefold(), -learner.score,
            learner.name.casefold(), learner.learner_id
        ),
    )
    for learner in key_sorted:
        print(f"   {learner.course:<12} {learner.score:>5.1f} "
              f"{learner.name:<16} {learner.learner_id}")

    comparator_sorted = sorted(
        (RankedLearner(x.course, x.score, x.name, x.learner_id) for x in unique)
    )
    print("   Comparator-style total_ordering result matches key order:",
          [(x.course, x.name) for x in comparator_sorted] ==
          [(x.course, x.name) for x in key_sorted])

    print("\n4) Lazy generator batches (3 learners per batch):")
    for batch_number, batch in enumerate(batch_generator(unique, 3), start=1):
        print(f"   Batch {batch_number}: " +
              ", ".join(f"{learner.learner_id}:{learner.name}" for learner in batch))

    print("\n5) Prerequisite eligibility with frozenset and set operations:")
    prerequisites = frozenset({"Python Basics", "Programming Logic"})
    for learner in unique:
        completed = set(learner.completed_courses)
        missing = prerequisites - completed
        eligible = prerequisites <= completed
        print(f"   {learner.name:<12} eligible={eligible} "
              f"missing={sorted(missing)}")


if __name__ == "__main__":
    main()
