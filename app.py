from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({
        "project": "AI Code Fixer",
        "status": "deployed",
        "message": "AI Code Fixer is running."
    })