from flask import Flask, jsonify, request
import subprocess
import sys

app = Flask(__name__)

@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "https://spumdorms.tech"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Private-Network"] = "true"
    return response

@app.route("/")
def home():
    return "Server running"

@app.route("/scan", methods=["GET", "OPTIONS"])
def scan():
    if request.method == "OPTIONS":
        return ("", 204)

    output = subprocess.check_output(
        [sys.executable, "recognizeinator.py"]
    ).decode().strip()

    parts = output.split("|")
    resident_id = int(parts[0]) if parts[0].isdigit() else 0
    proof_path = parts[1] if len(parts) > 1 else ""

    return jsonify({
        "resident_id": resident_id,
        "proof_path": proof_path
    })

@app.route("/enroll/<resident_id>", methods=["GET", "OPTIONS"])
def enroll(resident_id):
    if request.method == "OPTIONS":
        return ("", 204)

    output = subprocess.check_output(
        [sys.executable, "referenceinator.py", str(resident_id)]
    ).decode().strip()

    if "CANCELLED" in output:
        return jsonify({"status": "CANCELLED"})

    subprocess.check_output([sys.executable, "build_encodings.py"])
    return jsonify({"status": "OK"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
