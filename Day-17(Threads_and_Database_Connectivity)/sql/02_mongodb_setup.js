
db = db.getSiblingDB("learning_platform");

db.feedback.createIndex({ learner_id: 1, created_at: -1 });
db.feedback.createIndex({ course_id: 1 });

db.feedback.insertOne({
  learner_id: 1,
  course_id: "PY101",
  rating: 5,
  comment: "Clear examples and useful exercises",
  created_at: new Date()
});

db.activity_logs.createIndex({ learner_id: 1, created_at: -1 });
db.activity_logs.createIndex({ event_type: 1, created_at: -1 });
