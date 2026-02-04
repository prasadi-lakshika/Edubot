from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import json, random, pickle, numpy as np
import nltk
from nltk.stem import PorterStemmer
from tensorflow.keras.models import load_model
import os
import subprocess
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

stemmer = PorterStemmer()
model = None
intents = None
words = None
classes = None

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Replace with a secure key

# DB Connection
from db_config import get_db_connection

def ensure_nltk_data():
    """Ensure required NLTK resources are available."""
    try:
        nltk.data.find("tokenizers/punkt")
    except LookupError:
        nltk.download("punkt")
    try:
        nltk.data.find("tokenizers/punkt_tab")
    except LookupError:
        nltk.download("punkt_tab")

ensure_nltk_data()

def ensure_model_artifacts():
    """
    Ensure the ML model artifacts exist; if not, run training to generate them.
    """
    needed = ["chatbot_model.h5", "words.pkl", "classes.pkl"]
    if all(os.path.exists(p) for p in needed):
        return
    print("Model artifacts missing. Training chatbot model (this may take a few minutes)...")
    subprocess.run([sys.executable, "train_chatbot.py"], check=True)


def load_assets():
    """
    Load model + NLP assets into globals after ensuring they're present.
    """
    global model, intents, words, classes
    ensure_model_artifacts()
    model = load_model("chatbot_model.h5")
    intents = json.loads(open("intents.json", encoding="utf-8").read())
    words = pickle.load(open("words.pkl", "rb"))
    classes = pickle.load(open("classes.pkl", "rb"))


load_assets()

def clean_up(sentence):
    sentence_words = nltk.word_tokenize(sentence)
    sentence_words = [stemmer.stem(word.lower()) for word in sentence_words]
    return sentence_words

def bag_of_words(sentence):
    sentence_words = clean_up(sentence)
    bag = [0] * len(words)
    for w in sentence_words:
        for i, word in enumerate(words):
            if word == w:
                bag[i] = 1
    return np.array(bag)

def predict_class(sentence):
    bow = bag_of_words(sentence)
    res = model.predict(np.array([bow]))[0]
    ERROR_THRESHOLD = 0.6
    results = [(i, r) for i, r in enumerate(res) if r > ERROR_THRESHOLD]
    results.sort(key=lambda x: x[1], reverse=True)
    return [{"intent": classes[r[0]], "probability": str(r[1])} for r in results]

def get_response(intents_list, user_input):
    if not intents_list:
        return "Sorry, I didn't understand that."

    tag = intents_list[0]['intent']
    print(f"DEBUG: Predicted intent tag: {tag}")
    if tag == "courses_offered":
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT course_name FROM courses")
        courses = cursor.fetchall()
        cursor.close()
        conn.close()
        print(f"DEBUG: Courses fetched from DB: {courses}")
        return "Available courses: " + ", ".join(course["course_name"] for course in courses)
    elif tag == "faq" or tag == "course_details":
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT question, answer FROM faqs")
        faqs = cursor.fetchall()
        # Find matching FAQ answer based on user input keywords
        for faq in faqs:
            question, answer = faq["question"], faq["answer"]
            if question.lower() in user_input.lower():
                cursor.close()
                conn.close()
                return answer
        if tag == "course_details":
            # If no FAQ match, try to get course details from courses table
            cursor.execute("SELECT course_name, duration_months, fee FROM courses")
            courses = cursor.fetchall()
            for course in courses:
                course_name = course["course_name"]
                duration = course["duration_months"]
                fee = course["fee"]
                if course_name.lower() in user_input.lower():
                    cursor.close()
                    conn.close()
                    return f"The {course_name} course lasts {duration} months. The fee is {fee}."
            cursor.close()
            conn.close()
            return "Fees vary by course. Let me know the course you're interested in, and I'll provide the details."
        else:
            cursor.close()
            conn.close()
            return "I'm sorry, I couldn't find an answer to your question. Please try rephrasing or ask something else."
    else:
        for intent in intents['intents']:
            if intent['tag'] == tag:
                return random.choice(intent['responses'])

def get_quick_replies(tag):
    # For dynamic quick replies based on database data
    if tag == "courses_offered":
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT course_name FROM courses")
        courses = cursor.fetchall()
        cursor.close()
        conn.close()
        # Return course names as quick replies
        return [course["course_name"] for course in courses]
    elif tag == "faq" or tag == "course_details":
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT question FROM faqs")
        faqs = cursor.fetchall()
        cursor.close()
        conn.close()
        # Return FAQ questions as quick replies excluding "Scholarship information"
        return [faq["question"] for faq in faqs if faq["question"].lower() != "scholarship information"]
    else:
        for intent in intents['intents']:
            if intent['tag'] == tag:
                return intent.get('patterns', [])
    return []

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/get", methods=["POST"])
def chatbot_response():
    try:
        msg = request.form["msg"]
        ints = predict_class(msg)
        res = get_response(ints, msg)
        quick_replies = []
        if ints:
            quick_replies = get_quick_replies(ints[0]['intent'])
        return jsonify({"response": res, "quick_replies": quick_replies})
    except Exception as e:
        # Log the error server-side for debugging
        print(f"ERROR in /get: {e}")
        return jsonify({"response": "Sorry, something went wrong on our side.", "quick_replies": []}), 500

# Admin credentials (for demo purposes)
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

def is_logged_in():
    return session.get('logged_in')

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            flash("Logged in successfully.", "success")
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid credentials.", "danger")
    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop('logged_in', None)
    flash("Logged out successfully.", "success")
    return redirect(url_for('admin_login'))

@app.route("/admin/dashboard")
def admin_dashboard():
    if not is_logged_in():
        return redirect(url_for('admin_login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT course_id, course_name, category, duration_months, fee, certification, description FROM courses")
    courses = cursor.fetchall()
    cursor.execute("SELECT branch_id, name, address, contact FROM branches")
    branches = cursor.fetchall()
    cursor.execute("SELECT faq_id, question, answer, tag FROM faqs")
    faqs = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("admin_dashboard.html", courses=courses, branches=branches, faqs=faqs)

# Courses CRUD
@app.route("/admin/course/add", methods=["POST"])
def admin_add_course():
    if not is_logged_in():
        return redirect(url_for('admin_login'))
    course_name = request.form.get("course_name")
    category = request.form.get("category")
    duration_months = request.form.get("duration_months")
    fee = request.form.get("fee")
    certification = 1 if request.form.get("certification") else 0
    description = request.form.get("description")
    if course_name:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO courses (course_name, category, duration_months, fee, certification, description) VALUES (%s, %s, %s, %s, %s, %s)",
            (course_name, category, duration_months, fee, certification, description)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("Course added successfully.", "success")
    else:
        flash("Course name cannot be empty.", "danger")
    return redirect(url_for('admin_dashboard'))

@app.route("/admin/course/edit/<int:course_id>", methods=["POST"])
def admin_edit_course(course_id):
    if not is_logged_in():
        return redirect(url_for('admin_login'))
    course_name = request.form.get("course_name")
    category = request.form.get("category")
    duration_months = request.form.get("duration_months")
    fee = request.form.get("fee")
    certification = 1 if request.form.get("certification") else 0
    description = request.form.get("description")
    if course_name:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE courses SET course_name = %s, category = %s, duration_months = %s, fee = %s, certification = %s, description = %s WHERE course_id = %s",
            (course_name, category, duration_months, fee, certification, description, course_id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("Course updated successfully.", "success")
    else:
        flash("Course name cannot be empty.", "danger")
    return redirect(url_for('admin_dashboard'))

@app.route("/admin/course/delete/<int:course_id>", methods=["POST"])
def admin_delete_course(course_id):
    if not is_logged_in():
        return redirect(url_for('admin_login'))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM courses WHERE course_id = %s", (course_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Course deleted successfully.", "success")
    return redirect(url_for('admin_dashboard'))

# Branches CRUD
@app.route("/admin/branch/add", methods=["POST"])
def admin_add_branch():
    if not is_logged_in():
        return redirect(url_for('admin_login'))
    name = request.form.get("name")
    address = request.form.get("address")
    contact = request.form.get("contact")
    if name:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO branches (name, address, contact) VALUES (%s, %s, %s)",
            (name, address, contact)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("Branch added successfully.", "success")
    else:
        flash("Branch name cannot be empty.", "danger")
    return redirect(url_for('admin_dashboard'))

@app.route("/admin/branch/edit/<int:branch_id>", methods=["POST"])
def admin_edit_branch(branch_id):
    if not is_logged_in():
        return redirect(url_for('admin_login'))
    name = request.form.get("name")
    address = request.form.get("address")
    contact = request.form.get("contact")
    if name:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE branches SET name = %s, address = %s, contact = %s WHERE branch_id = %s",
            (name, address, contact, branch_id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("Branch updated successfully.", "success")
    else:
        flash("Branch name cannot be empty.", "danger")
    return redirect(url_for('admin_dashboard'))

@app.route("/admin/branch/delete/<int:branch_id>", methods=["POST"])
def admin_delete_branch(branch_id):
    if not is_logged_in():
        return redirect(url_for('admin_login'))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM branches WHERE branch_id = %s", (branch_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Branch deleted successfully.", "success")
    return redirect(url_for('admin_dashboard'))

# FAQs CRUD
@app.route("/admin/faq/add", methods=["POST"])
def admin_add_faq():
    if not is_logged_in():
        return redirect(url_for('admin_login'))
    question = request.form.get("question")
    answer = request.form.get("answer")
    tag = request.form.get("tag")
    if question and answer:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO faqs (question, answer, tag) VALUES (%s, %s, %s)",
            (question, answer, tag)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("FAQ added successfully.", "success")
    else:
        flash("Question and answer cannot be empty.", "danger")
    return redirect(url_for('admin_dashboard'))

@app.route("/admin/faq/edit/<int:faq_id>", methods=["POST"])
def admin_edit_faq(faq_id):
    if not is_logged_in():
        return redirect(url_for('admin_login'))
    question = request.form.get("question")
    answer = request.form.get("answer")
    tag = request.form.get("tag")
    if question and answer:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE faqs SET question = %s, answer = %s, tag = %s WHERE faq_id = %s",
            (question, answer, tag, faq_id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("FAQ updated successfully.", "success")
    else:
        flash("Question and answer cannot be empty.", "danger")
    return redirect(url_for('admin_dashboard'))

@app.route("/admin/faq/delete/<int:faq_id>", methods=["POST"])
def admin_delete_faq(faq_id):
    if not is_logged_in():
        return redirect(url_for('admin_login'))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM faqs WHERE faq_id = %s", (faq_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("FAQ deleted successfully.", "success")
    return redirect(url_for('admin_dashboard'))

if __name__ == "__main__":
    app.run(debug=True)
