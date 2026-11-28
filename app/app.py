import os
from flask import Flask, request, jsonify, render_template, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///tasks.db")
db = SQLAlchemy(app)
metrics = PrometheusMetrics(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    done = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

with app.app_context():
    db.create_all()

def current_user():
    return session.get("user_id")

@app.route("/health")
def health():
    return jsonify(status="ok", version=os.environ.get("APP_VERSION", "blue"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        u, p = request.form["username"], request.form["password"]
        if User.query.filter_by(username=u).first():
            return render_template("login.html", error="User exists", mode="register"), 400
        db.session.add(User(username=u, password=generate_password_hash(p)))
        db.session.commit()
        return redirect(url_for("login"))
    return render_template("login.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form["username"]).first()
        if user and check_password_hash(user.password, request.form["password"]):
            session["user_id"] = user.id
            return redirect(url_for("index"))
        return render_template("login.html", error="Invalid credentials", mode="login"), 401
    return render_template("login.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
def index():
    if not current_user():
        return redirect(url_for("login"))
    tasks = Task.query.filter_by(user_id=current_user()).all()
    return render_template("index.html", tasks=tasks, version=os.environ.get("APP_VERSION", "blue"))

@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    if not current_user():
        return jsonify(error="unauthorized"), 401
    tasks = Task.query.filter_by(user_id=current_user()).all()
    return jsonify([{"id": t.id, "title": t.title, "done": t.done} for t in tasks])

@app.route("/api/tasks", methods=["POST"])
def create_task():
    if not current_user():
        return jsonify(error="unauthorized"), 401
    data = request.get_json(silent=True) or request.form
    if not data.get("title"):
        return jsonify(error="title required"), 400
    t = Task(title=data["title"], user_id=current_user())
    db.session.add(t)
    db.session.commit()
    return jsonify(id=t.id, title=t.title, done=t.done), 201

@app.route("/api/tasks/<int:tid>", methods=["PUT"])
def update_task(tid):
    t = db.session.get(Task, tid)
    if not t or t.user_id != current_user():
        return jsonify(error="not found"), 404
    data = request.get_json(silent=True) or {}
    t.title = data.get("title", t.title)
    t.done = data.get("done", t.done)
    db.session.commit()
    return jsonify(id=t.id, title=t.title, done=t.done)

@app.route("/api/tasks/<int:tid>", methods=["DELETE"])
def delete_task(tid):
    t = db.session.get(Task, tid)
    if not t or t.user_id != current_user():
        return jsonify(error="not found"), 404
    db.session.delete(t)
    db.session.commit()
    return jsonify(deleted=tid)

@app.errorhandler(404)
def not_found(e):
    return jsonify(error="not found"), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify(error="internal server error"), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
