from flask import Flask, render_template, request, jsonify
from flask_jwt_extended import JWTManager, create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from utils.database import init_db, save_user, get_user
from model.detector import analyze_media

import os

# ==========================================
# ADMIN CONFIG
# ==========================================

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "BioSecure@123"

# ==========================================
# FLASK APP
# ==========================================

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="assets",
    static_url_path="/assets"
)

app.config["JWT_SECRET_KEY"] = (
    "BioSecureAI2026SuperSecretKey123456789"
)

jwt = JWTManager(app)

# ==========================================
# DATABASE
# ==========================================

init_db()

# ==========================================
# UPLOAD FOLDER
# ==========================================

UPLOAD_FOLDER = "assets/uploads"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ==========================================
# PAGES
# ==========================================

@app.route("/")
def home():
    return render_template("login.html")


@app.route("/register-page")
def register_page():
    return render_template("register.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/history")
def history():
    return render_template("history.html")


# Development version (no JWT on page load)

@app.route("/admin")
def admin():
    return render_template("admin.html")


# ==========================================
# REGISTER
# ==========================================

@app.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    if not username or not password:

        return jsonify({
            "error": "Username and password required"
        }), 400

    hashed = generate_password_hash(password)

    success = save_user(
        username,
        hashed
    )

    if success:

        return jsonify({
            "message": "Registration Successful"
        })

    return jsonify({
        "error": "Username already exists"
    }), 400


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    # ADMIN LOGIN

    if (
        username == ADMIN_USERNAME
        and password == ADMIN_PASSWORD
    ):

        token = create_access_token(
            identity=ADMIN_USERNAME
        )

        return jsonify({

            "access_token": token,

            "role": "admin"

        })

    # USER LOGIN

    user = get_user(username)

    if user:

        if check_password_hash(
            user[2],
            password
        ):

            token = create_access_token(
                identity=username
            )

            return jsonify({

                "access_token": token,

                "role": "user"

            })

    return jsonify({

        "error": "Invalid Credentials"

    }), 401


# ==========================================
# ANALYZE
# ==========================================

@app.route("/analyze", methods=["POST"])
def analyze():

    try:

        if "file" not in request.files:

            return jsonify({

                "error": "No file uploaded"

            }), 400

        file = request.files["file"]

        if not file.filename or file.filename == "":

            return jsonify({

                "error": "No file selected"

            }), 400

        filename = secure_filename(
            file.filename
        )

        filepath = os.path.join(

            app.config["UPLOAD_FOLDER"],

            filename

        )

        file.save(filepath)

        result = analyze_media(filepath)

        return jsonify(result)

    except Exception as e:

        print(e)

        return jsonify({

            "error": str(e)

        }), 500


# ==========================================
# RUN
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )