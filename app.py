import json
import os
from flask import Flask, render_template, request, jsonify, session
from anthropic import Anthropic
from matcher import score_match, find_top_matches

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "matrimonial-secret-key")

client = Anthropic()

with open("profiles.json", "r") as f:
    profiles = json.load(f)

SYSTEM_PROMPT = """You are a warm, helpful matrimonial assistant called "Rishta AI". You help users:
1. Browse and search for compatible profiles
2. Find matches based on preferences (age, location, religion, profession, etc.)
3. Get details about specific profiles
4. Understand compatibility between profiles

You have access to a database of matrimonial profiles:
""" + json.dumps(profiles, indent=2) + """

Guidelines:
- Be warm, respectful, and culturally sensitive
- Suggest multiple matches when relevant
- Highlight compatibility factors clearly
- Use emojis tastefully to keep the tone friendly
- When asked for matches, mention the compatibility score context
- Always maintain dignity and privacy of all profiles
- Answer in concise, friendly paragraphs — not overly long responses"""


@app.route("/")
def index():
    session.clear()
    return render_template("index.html", profiles=profiles)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message", "").strip()

    if "history" not in session:
        session["history"] = []

    session["history"].append({"role": "user", "content": user_message})

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=session["history"]
    )

    reply = response.content[0].text
    session["history"].append({"role": "assistant", "content": reply})
    session.modified = True

    return jsonify({"reply": reply})


@app.route("/api/match/<int:profile_id>")
def get_matches(profile_id):
    profile = next((p for p in profiles if p["id"] == profile_id), None)
    if not profile:
        return jsonify({"error": "Profile not found"}), 404

    matches = find_top_matches(profile, profiles, top_n=3)
    result = []
    for m in matches:
        result.append({
            "profile": m["profile"],
            "score": m["score"]
        })
    return jsonify({"profile": profile, "matches": result})


@app.route("/api/score/<int:id1>/<int:id2>")
def get_score(id1, id2):
    p1 = next((p for p in profiles if p["id"] == id1), None)
    p2 = next((p for p in profiles if p["id"] == id2), None)
    if not p1 or not p2:
        return jsonify({"error": "Profile not found"}), 404
    score = score_match(p1, p2)
    return jsonify({"score": score})


@app.route("/api/profiles")
def get_profiles():
    return jsonify(profiles)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
