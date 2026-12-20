from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from time import perf_counter, sleep
import os
import random


class RepositoryError(Exception):
    pass


class ConnectionUnavailableError(RepositoryError):
    pass


class FeedbackRepository:
    """MongoDB feedback repository. Never logs URI or credentials."""
    def __init__(self, client, database="learning_platform"):
        self.client = client
        self.collection = self.client[database]["feedback"]

    def add_feedback(self, learner_id, course_id, rating, comment):
        document = {
            "learner_id": learner_id,
            "course_id": course_id,
            "rating": int(rating),
            "comment": comment,
            "created_at": datetime.now(timezone.utc),
        }
        result = self.collection.insert_one(document)
        return str(result.inserted_id)

    def find_feedback(self, learner_id):
        cursor = self.collection.find(
            {"learner_id": learner_id},
            {"_id": 0, "learner_id": 1, "course_id": 1, "rating": 1,
             "comment": 1, "created_at": 1}
        ).sort("created_at", -1)
        return list(cursor)

    def update_feedback(self, learner_id, course_id, rating, comment):
        result = self.collection.update_one(
            {"learner_id": learner_id, "course_id": course_id},
            {"$set": {"rating": int(rating), "comment": comment,
                      "updated_at": datetime.now(timezone.utc)}}
        )
        return result.modified_count

    def delete_feedback(self, learner_id, course_id):
        result = self.collection.delete_one(
            {"learner_id": learner_id, "course_id": course_id}
        )
        return result.deleted_count

    def create_indexes(self):
        self.collection.create_index([("learner_id", 1), ("created_at", -1)])
        self.collection.create_index([("course_id", 1)])
        return "learner/date and course indexes created"


class LearnerDAO:
    """SQL Server learner/progress view access."""
    def __init__(self, connection):
        self.connection = connection

    def get_progress(self, learner_id):
        cursor = self.connection.cursor()
        try:
            cursor.execute(
                "SELECT learner_id, learner_name, course_id, progress_percent, "
                "last_accessed FROM dbo.vw_learner_progress WHERE learner_id = ?",
                learner_id
            )
            return cursor.fetchall()
        finally:
            cursor.close()


class LearnerActivityService:
    def __init__(self, learner_dao, feedback_repository):
        self.learner_dao = learner_dao
        self.feedback_repository = feedback_repository

    def get_learner_activity(self, learner_id):
        """Combine relational progress and document feedback in one response."""
        return {
            "learner_id": learner_id,
            "progress": self.learner_dao.get_progress(learner_id),
            "feedback": self.feedback_repository.find_feedback(learner_id),
        }


def connect_mongo_with_retry(uri: str, attempts=3, timeout_ms=3000):
    """Bounded retries; connection string is never printed or logged."""
    try:
        from pymongo import MongoClient
        from pymongo.errors import PyMongoError
    except ImportError as exc:
        raise RuntimeError("Install pymongo from requirements.txt") from exc

    last_error = None
    for attempt in range(1, attempts + 1):
        client = MongoClient(
            uri,
            serverSelectionTimeoutMS=timeout_ms,
            connectTimeoutMS=timeout_ms,
            socketTimeoutMS=timeout_ms,
        )
        try:
            client.admin.command("ping")
            return client
        except PyMongoError as exc:
            last_error = exc
            client.close()
            if attempt < attempts:
                sleep(0.25 * attempt)
    raise ConnectionUnavailableError(
        f"MongoDB unavailable after {attempts} attempts ({type(last_error).__name__})"
    ) from last_error


def load_feedback_for_learner(repository, learner_id):
    last_error = None
    for attempt in range(3):
        try:
            return repository.find_feedback(learner_id)
        except Exception as exc:
            last_error = exc
            if attempt < 2:
                sleep(0.1 * (attempt + 1))
    raise RepositoryError("Feedback lookup failed after retries") from last_error


def concurrent_feedback_load(repository, learner_ids):
    start = perf_counter()
    results = {}
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = {
            pool.submit(load_feedback_for_learner, repository, learner_id): learner_id
            for learner_id in learner_ids
        }
        for future in as_completed(futures):
            learner_id = futures[future]
            results[learner_id] = future.result()
    return results, perf_counter() - start


class DemoFeedbackRepository:
    """Offline fake with the same methods, allowing a no-database demonstration."""
    def __init__(self):
        self.items = {}
        self.lock = __import__("threading").Lock()

    def add_feedback(self, learner_id, course_id, rating, comment):
        key = (learner_id, course_id)
        with self.lock:
            self.items[key] = {
                "learner_id": learner_id, "course_id": course_id,
                "rating": rating, "comment": comment
            }
        return f"demo-{learner_id}-{course_id}"

    def find_feedback(self, learner_id):
        sleep(0.01)
        with self.lock:
            return [dict(v) for (lid, _), v in self.items.items() if lid == learner_id]

    def update_feedback(self, learner_id, course_id, rating, comment):
        with self.lock:
            key = (learner_id, course_id)
            if key not in self.items:
                return 0
            self.items[key].update(rating=rating, comment=comment)
            return 1

    def delete_feedback(self, learner_id, course_id):
        with self.lock:
            return int(self.items.pop((learner_id, course_id), None) is not None)

    def create_indexes(self):
        return "demo indexes (MongoDB indexes are defined in FeedbackRepository)"


def offline_demo():
    print("LEARNER FEEDBACK & ACTIVITY DEMO")
    repo = DemoFeedbackRepository()
    for learner_id in range(1, 51):
        repo.add_feedback(learner_id, "PY101", 4 + learner_id % 2, "Useful course")
    print("Feedback inserted for 50 learners.")
    print("Learner 7 feedback:", repo.find_feedback(7))
    print("Index design:", repo.create_indexes())
    start = perf_counter()
    sequential = {i: repo.find_feedback(i) for i in range(1, 51)}
    sequential_time = perf_counter() - start
    concurrent, concurrent_time = concurrent_feedback_load(repo, range(1, 51))
    assert len(sequential) == len(concurrent) == 50
    print(f"50 learner reads – sequential: {sequential_time:.5f}s, "
          f"ThreadPoolExecutor: {concurrent_time:.5f}s")
    print("Timings depend on machine and database latency; concurrency benefits I/O waits.")
    print("SQL Server stores learner identity/course/progress; MongoDB stores flexible")
    print("feedback/activity documents. The service combines both without duplicating truth.")


def main():
    offline_demo()
    print("\nFor live MongoDB, set MONGODB_URI (never print it) and install requirements.")
    print("For live SQL Server, set SQLSERVER_CONNECTION_STRING and apply SQL scripts.")


if __name__ == "__main__":
    main()
