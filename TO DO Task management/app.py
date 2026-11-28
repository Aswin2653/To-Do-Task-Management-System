from bson import ObjectId
from flask import Flask, jsonify, request, send_from_directory
from pymongo import MongoClient

app = Flask(__name__)

# Connect to Local MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["task_manager_db"]
todos_collection = db["tasks"]


# 1. Serve your exact HTML file as the homepage
@app.route("/")
def index():
  return send_from_directory(".", "structure.html")


# 2. Map /style.css to your exact design.txt file
@app.route("/style.css")
def style():
  return send_from_directory(".", "design.txt", mimetype="text/css")


# 3. Map /script.js to your exact taskmanager.txt file
@app.route("/script.js")
def script():
  return send_from_directory(
      ".", "taskmanager.txt", mimetype="application/javascript"
  )


# --- API Endpoints for MongoDB ---


# GET all tasks
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
  tasks = []
  for task in todos_collection.find():
    task["id"] = str(task["_id"])  # Map MongoDB _id to string id
    del task["_id"]
    tasks.append(task)
  return jsonify(tasks), 200


# POST a new task
@app.route("/api/tasks", methods=["POST"])
def add_task():
  data = request.json
  if not data or not data.get("title"):
    return jsonify({"error": "Title is required"}), 400

  new_task = {
      "title": data.get("title"),
      "description": data.get("description", ""),
      "priority": data.get("priority", "Medium"),
      "due_date": data.get("due_date", ""),
      "completed": False,
  }

  result = todos_collection.insert_one(new_task)
  new_task["id"] = str(result.inserted_id)
  del new_task["_id"]

  return jsonify(new_task), 201


# PUT (Update) a task or toggle completion
@app.route("/api/tasks/<task_id>", methods=["PUT"])
def update_task(task_id):
  data = request.json
  update_data = {}

  if "title" in data:
    update_data["title"] = data["title"]
  if "description" in data:
    update_data["description"] = data["description"]
  if "priority" in data:
    update_data["priority"] = data["priority"]
  if "due_date" in data:
    update_data["due_date"] = data["due_date"]
  if "completed" in data:
    update_data["completed"] = data["completed"]

  if not update_data:
    return jsonify({"error": "No fields to update"}), 400

  result = todos_collection.update_one(
      {"_id": ObjectId(task_id)}, {"$set": update_data}
  )

  if result.matched_count == 0:
    return jsonify({"error": "Task not found"}), 404

  return jsonify({"message": "Task updated successfully"}), 200


# DELETE a task
@app.route("/api/tasks/<task_id>", methods=["DELETE"])
def delete_task(task_id):
  result = todos_collection.delete_one({"_id": ObjectId(task_id)})

  if result.deleted_count == 0:
    return jsonify({"error": "Task not found"}), 404

  return jsonify({"message": "Task deleted successfully"}), 200


if __name__ == "__main__":
  app.run(debug=True)