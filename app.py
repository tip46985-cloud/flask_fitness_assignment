from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fitness_center.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
ma = Marshmallow(app)

# -------------------- MODELS --------------------
class Member(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=False)
    workouts = db.relationship("WorkoutSession", backref="member", lazy=True)

class WorkoutSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    workout_type = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey("member.id"), nullable=False)

with app.app_context():
    db.create_all()

# -------------------- SCHEMAS --------------------
class MemberSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Member
        load_instance = True

class WorkoutSessionSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = WorkoutSession
        load_instance = True

member_schema = MemberSchema()
members_schema = MemberSchema(many=True)
workout_schema = WorkoutSessionSchema()
workouts_schema = WorkoutSessionSchema(many=True)

# -------------------- ROUTES --------------------
# CRUD for Members
@app.route("/members", methods=["POST"])
def add_member():
    data = request.json
    new_member = Member(name=data["name"], email=data["email"], age=data["age"])
    db.session.add(new_member)
    db.session.commit()
    return member_schema.jsonify(new_member), 201

@app.route("/members", methods=["GET"])
def get_members():
    members = Member.query.all()
    return members_schema.jsonify(members)

@app.route("/members/<int:id>", methods=["GET"])
def get_member(id):
    member = Member.query.get_or_404(id)
    return member_schema.jsonify(member)

@app.route("/members/<int:id>", methods=["PUT"])
def update_member(id):
    member = Member.query.get_or_404(id)
    data = request.json
    member.name = data.get("name", member.name)
    member.email = data.get("email", member.email)
    member.age = data.get("age", member.age)
    db.session.commit()
    return member_schema.jsonify(member)

@app.route("/members/<int:id>", methods=["DELETE"])
def delete_member(id):
    member = Member.query.get_or_404(id)
    db.session.delete(member)
    db.session.commit()
    return jsonify({"message": "Member deleted successfully!"})

# CRUD for Workout Sessions
@app.route("/workouts", methods=["POST"])
def add_workout():
    data = request.json
    new_workout = WorkoutSession(
        workout_type=data["workout_type"],
        duration=data["duration"],
        member_id=data["member_id"]
    )
    db.session.add(new_workout)
    db.session.commit()
    return workout_schema.jsonify(new_workout), 201

@app.route("/workouts", methods=["GET"])
def get_workouts():
    workouts = WorkoutSession.query.all()
    return workouts_schema.jsonify(workouts)

@app.route("/members/<int:member_id>/workouts", methods=["GET"])
def get_member_workouts(member_id):
    workouts = WorkoutSession.query.filter_by(member_id=member_id).all()
    return workouts_schema.jsonify(workouts)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")


