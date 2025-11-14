from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models import User
import requests

main = Blueprint('main', __name__)

CITY = "Arua,UG"
WEATHER_API_KEY = "5426292bf9558ale57d3746f0b7b0201"
WIKI_API_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"

# ---------------- Home Page ----------------


@main.route('/')
def home():
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={WEATHER_API_KEY}&units=metric"
        data = requests.get(url).json()
        weather = {
            "name": data.get("name", CITY),
            "temp": round(data["main"]["temp"], 1) if "main" in data else "N/A",
            "description": data["weather"][0]["description"].capitalize() if "weather" in data else "N/A",
            "icon": data["weather"][0]["icon"] if "weather" in data else "01d"
        }
    except:
        weather = {"name": CITY, "temp": "N/A",
                   "description": "Unable to fetch", "icon": "01d"}
    return render_template("index.html", weather=weather)


# ---------------- Register Page ----------------


@main.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm = request.form['confirm']

        if password != confirm:
            error = "Passwords do not match"
        elif User.query.filter_by(email=email).first() or User.query.filter_by(username=username).first():
            error = "Account already exists, please log in"
        else:
            user = User(username=username, email=email, password=password)
            db.session.add(user)
            db.session.commit()
            flash("Account created! Please log in.")
            return redirect(url_for('main.crops'))
    return render_template("register.html", error=error)

# ---------------- Login Page ----------------


@main.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            flash(f"Welcome {user.username}!")
            return redirect(url_for('main.crop'))
        else:
            error = "Invalid credentials or account does not exist. Please register."
    return render_template("login.html", error=error)
# Crops page


@main.route("/crops")
def crops():
    # Example data for crops (this will later be fetched from a database or API)
    crops_data = [
        {"name": "Maize", "description": "A staple food crop rich in carbohydrates.",
            "image": "maize.jpg"},
        {"name": "Beans", "description": "A protein-rich crop that improves soil fertility.",
            "image": "beans.jpg"},
        {"name": "Cassava", "description": "A drought-resistant root crop used for flour and animal feed.",
            "image": "cassava.jpg"}
    ]
    return render_template("crops.html", crops=crops_data)
