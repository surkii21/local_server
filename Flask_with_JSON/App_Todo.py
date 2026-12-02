import os

from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, url_for
from pymongo import MongoClient

# ---------- Setup ----------
load_dotenv()  # reads MONGO_URI (and optional DB_NAME) from the .env file

app = Flask(__name__)

client = MongoClient(os.getenv("MONGO_URI"), serverSelectionTimeoutMS=5000)
db = client[os.getenv("DB_NAME", "formdb")]


# ---------- Already in main: contact form ----------
@app.route("/", methods=["GET", "POST"])
def form():
    if request.method == "POST":
        try:
            db.submissions.insert_one(request.form.to_dict())
            return redirect(url_for("success"))
        except Exception as e:
            # Show the error on the same page (no redirect)
            return render_template("form.html", error=str(e), values=request.form)
    return render_template("form.html", error=None, values={})


# ======================= master_2 (BACKEND) =======================
# Also add "jsonify" to the "from flask import ..." line at the top.
@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():
    # Accepts JSON (sent by the To-Do page) or normal form data
    data = request.get_json(silent=True) or request.form

    item_name = (data.get("itemName") or "").strip()
    item_description = (data.get("itemDescription") or "").strip()

    # Both fields are required
    if not item_name or not item_description:
        return jsonify(error="itemName and itemDescription are required."), 400

    try:
        result = db.todos.insert_one(
            {"itemName": item_name, "itemDescription": item_description}
        )
        return jsonify(message="To-do item saved", id=str(result.inserted_id)), 201
    except Exception as e:
        return jsonify(error=f"Database error: {e}"), 500
# ===================== end master_2 =====================


# ---------- Already in main: success page ----------
@app.route("/success")
def success():
    return render_template("success.html")


# ======================= master_1 (FRONTEND) =======================
@app.route("/todo")
def todo():
    return render_template("todo.html")
# ===================== end master_1 =====================


if __name__ == "__main__":
    app.run(debug=True)