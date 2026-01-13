import os
from flask import Flask, jsonify, request
from flask_migrate import Migrate
from models import db, Hero, Power, HeroPower

# --------------------
# App setup
# --------------------
basedir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__)

# Ensure instance folder exists
instance_path = os.path.join(basedir, "instance")
os.makedirs(instance_path, exist_ok=True)

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(instance_path, "superheroes.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize extensions
db.init_app(app)
migrate = Migrate(app, db)

# --------------------
# Routes
# --------------------
@app.route("/")
def home():
    return jsonify({"message": "Superheroes API is running!"})

# ---------- HEROES ----------
@app.route("/heroes", methods=["GET"])
def get_heroes():
    heroes = Hero.query.all()
    return jsonify([
        {"id": h.id, "name": h.name, "super_name": h.super_name} for h in heroes
    ]), 200

@app.route("/heroes/<int:hero_id>", methods=["GET"])
def get_hero(hero_id):
    hero = Hero.query.get_or_404(hero_id)
    powers = [{"name": hp.power.name, "strength": hp.strength} for hp in hero.powers]
    return jsonify({"id": hero.id, "name": hero.name, "super_name": hero.super_name, "powers": powers})

@app.route("/heroes", methods=["POST"])
def create_hero():
    data = request.get_json()
    hero = Hero(name=data["name"], super_name=data["super_name"])
    db.session.add(hero)
    db.session.commit()
    return jsonify({"id": hero.id, "name": hero.name, "super_name": hero.super_name}), 201

@app.route("/heroes/<int:hero_id>", methods=["PATCH"])
def update_hero(hero_id):
    hero = Hero.query.get_or_404(hero_id)
    data = request.get_json()
    hero.name = data.get("name", hero.name)
    hero.super_name = data.get("super_name", hero.super_name)
    db.session.commit()
    return jsonify({"id": hero.id, "name": hero.name, "super_name": hero.super_name}), 200

@app.route("/heroes/<int:hero_id>", methods=["DELETE"])
def delete_hero(hero_id):
    hero = Hero.query.get_or_404(hero_id)
    db.session.delete(hero)
    db.session.commit()
    return jsonify({"message": "Hero deleted"}), 200

# ---------- POWERS ----------
@app.route("/powers", methods=["GET"])
def get_powers():
    powers = Power.query.all()
    return jsonify([{"id": p.id, "name": p.name, "description": p.description} for p in powers]), 200

# ---------- HERO-POWERS ----------
@app.route("/hero-powers", methods=["GET"])
def get_hero_powers():
    hps = HeroPower.query.all()
    return jsonify([{
        "id": hp.id,
        "hero": hp.hero.name,
        "power": hp.power.name,
        "strength": hp.strength
    } for hp in hps]), 200

# --------------------
# Run
# --------------------
if __name__ == "__main__":
    app.run(debug=True)
