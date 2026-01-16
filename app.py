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
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///" + os.path.join(instance_path, "superheroes.db")
)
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
        {"id": h.id, "name": h.name, "super_name": h.super_name}
        for h in heroes
    ]), 200


@app.route("/heroes/<int:hero_id>", methods=["GET"])
def get_hero(hero_id):
    hero = Hero.query.get_or_404(hero_id)

    powers = [
        {
            "id": hp.power.id,
            "name": hp.power.name,
            "description": hp.power.description,
            "strength": hp.strength
        }
        for hp in hero.powers
    ]

    return jsonify({
        "id": hero.id,
        "name": hero.name,
        "super_name": hero.super_name,
        "powers": powers
    }), 200


@app.route("/heroes", methods=["POST"])
def create_hero():
    data = request.get_json()

    hero = Hero(
        name=data.get("name"),
        super_name=data.get("super_name")
    )

    db.session.add(hero)
    db.session.commit()

    return jsonify({
        "id": hero.id,
        "name": hero.name,
        "super_name": hero.super_name
    }), 201


@app.route("/heroes/<int:hero_id>", methods=["PATCH"])
def update_hero(hero_id):
    hero = Hero.query.get_or_404(hero_id)
    data = request.get_json()

    hero.name = data.get("name", hero.name)
    hero.super_name = data.get("super_name", hero.super_name)

    db.session.commit()

    return jsonify({
        "id": hero.id,
        "name": hero.name,
        "super_name": hero.super_name
    }), 200


@app.route("/heroes/<int:hero_id>", methods=["DELETE"])
def delete_hero(hero_id):
    hero = Hero.query.get_or_404(hero_id)

    # Cascade handles hero_powers automatically
    db.session.delete(hero)
    db.session.commit()

    return "", 204


# ---------- POWERS ----------
@app.route("/powers", methods=["GET"])
def get_powers():
    powers = Power.query.all()
    return jsonify([
        {
            "id": p.id,
            "name": p.name,
            "description": p.description
        }
        for p in powers
    ]), 200


@app.route("/powers/<int:power_id>", methods=["GET"])
def get_power(power_id):
    power = Power.query.get_or_404(power_id)

    heroes = [
        {
            "id": hp.hero.id,
            "name": hp.hero.name,
            "super_name": hp.hero.super_name,
            "strength": hp.strength
        }
        for hp in power.heroes
    ]

    return jsonify({
        "id": power.id,
        "name": power.name,
        "description": power.description,
        "heroes": heroes
    }), 200


# ---------- HERO POWERS ----------
@app.route("/hero-powers", methods=["POST"])
def create_hero_power():
    data = request.get_json()

    hero_power = HeroPower(
        hero_id=data.get("hero_id"),
        power_id=data.get("power_id"),
        strength=data.get("strength")
    )

    db.session.add(hero_power)
    db.session.commit()

    return jsonify({
        "id": hero_power.id,
        "hero_id": hero_power.hero_id,
        "power_id": hero_power.power_id,
        "strength": hero_power.strength
    }), 201


# --------------------
# Run
# --------------------
if __name__ == "__main__":
    app.run(debug=True)
