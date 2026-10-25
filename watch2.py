
from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/api/bank")
def bank_api():
    print("[BANK] Request received:", request.url)

    data = request.args.get("answer")

    if not data:
        print("[BANK] ERROR: Missing answer parameter.")
        return jsonify({"error": "No text provided"}), 400

    data = data.lower()
    print("[BANK] Received analysis:", data)

    if "high" in data:
        output = "Based on data, review is strongly suggested."
        print("[BANK] Matched level: HIGH")

    elif "mid" in data:
        output = "Based on data, proceed with caution."
        print("[BANK] Matched level: MID")

    elif "low" in data:
        output = "Based on data, no action needed."
        print("[BANK] Matched level: LOW")

    else:
        output = "Unknown review level."
        print("[BANK] No recognized level found.")

    print("[BANK] Returning:", output)

    return jsonify({"response": output})


if __name__ == "__main__":
    app.run(debug=True, port=5001)

