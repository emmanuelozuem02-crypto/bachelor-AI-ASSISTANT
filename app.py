import json
import urllib.request
import urllib.error

from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask_ai():
    payload = request.get_json(silent=True) or {}
    question = str(payload.get("question", "")).strip()
    learning_preference = str(payload.get("learningPreference", "step-by-step"))
    study_focus = str(payload.get("studyFocus", "")).strip()[:120]

    preference_instructions = {
        "step-by-step": "Explain step by step using simple language.",
        "examples": "Teach with practical examples when useful.",
        "concise": "Give the key points first and keep the answer brief.",
        "detailed": "Give a detailed explanation with helpful context."
    }
    teaching_style = preference_instructions.get(
        learning_preference,
        preference_instructions["step-by-step"]
    )
    if study_focus:
        teaching_style += f" The student's main study subject is {study_focus}; use relevant examples when appropriate."

    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    data = {
        "model": "qwen2.5:3b",
        "messages": [
            {
                "role": "system",
                "content": "You are a friendly AI tutor for CESI students. " + teaching_style
            },
            {
                "role": "user",
                "content": question
            }
        ],
        "stream": False
    }

    try:
        req = urllib.request.Request(
            "http://localhost:11434/api/chat",
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(req, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        return jsonify({"answer": result["message"]["content"]})

    except Exception as error:
        print("Ollama error:", error)
        return jsonify({
            "error": "The AI Tutor could not answer. Check that Ollama is running."
        }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5001, use_reloader=False)
