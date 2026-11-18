from flask import Flask
import subprocess
import sys

app = Flask(__name__)

@app.route("/")
def home():
    return "Server running"

@app.route("/scan")
def scan():
    result = subprocess.check_output(
        [sys.executable, "recognizeinator.py"]
    ).decode().strip()

    return result

@app.route("/enroll/<resident_id>")
def enroll(resident_id):
    result = subprocess.check_output(
        [sys.executable, "referenceinator.py", resident_id]
    ).decode().strip()

    return result

@app.route("/build")
def build():
    subprocess.check_output(
        [sys.executable, "build_encodings.py"]
    )

    return "OK"

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000
    )