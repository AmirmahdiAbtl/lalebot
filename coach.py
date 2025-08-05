from flask import Blueprint, render_template, request, jsonify

coach_bp = Blueprint('coach', __name__)

@coach_bp.route("/", methods=["GET", "POST"])
def index():
    print("Received request for coaching session")
    if request.method == "POST":
        return render_template("error.html", error="Method not allowed"), 405
    # user_data = request.json
    # Start a coaching session with the provided user data
    print("Starting coaching session with user data:")
    return render_template("/coach/index.html")
