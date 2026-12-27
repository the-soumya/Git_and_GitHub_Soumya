from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import json
import os

app = Flask(__name__)

# MongoDB connection
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/"
)

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client["todo_database"]
collection = db["todo_items"]


@app.route("/")
def home():
    return render_template("index.html")


# JSON API
@app.route("/api")
def api():
    with open("data.json", "r") as file:
        data = json.load(file)

    return jsonify(data)


# Submit To-Do Item
@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():

    data = request.get_json(silent=True) or {}

    item_name = data.get("itemName")
    item_description = data.get("itemDescription")

    if not item_name or not item_description:
        return jsonify({
            "status": "error",
            "message": "Both fields are required"
        }), 400

    todo = {
        "itemName": item_name,
        "itemDescription": item_description,
        "createdAt": datetime.utcnow()
    }

    result = collection.insert_one(todo)

    return jsonify({
        "status": "success",
        "message": "To-Do item saved successfully",
        "itemId": str(result.inserted_id)
    }), 201


# Get all To-Do items
@app.route("/todos", methods=["GET"])
def get_todos():

    todos = list(collection.find())

    for todo in todos:
        todo["_id"] = str(todo["_id"])
        todo["createdAt"] = todo["createdAt"].isoformat()

    return jsonify(todos)

@app.route("/todo")
def todo_page():
    return render_template("todo.html")


@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():
    data = request.get_json(silent=True) or {}

    item_name = request.form.get("itemName") or data.get("itemName")
    item_description = request.form.get("itemDescription") or data.get("itemDescription")

if __name__ == "__main__":
    app.run(debug=True)