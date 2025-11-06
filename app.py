from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
import logging
import json
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

logging.basicConfig(
    filename="agent.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

def load_memory():
    try:
        with open("memory.json", "r", encoding="utf-8") as f:
            return f.read()
    except:
        return ""

agent_memory = load_memory()

def think_and_write_resume(prompt):
    global agent_memory

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "你是一个专业的简历撰写顾问。"},
            {"role": "assistant", "content": agent_memory},
            {"role": "user", "content": prompt}
        ]
    )

    reply = response.choices[0].message.content

    agent_memory += "\n" + reply
    with open("memory.json", "w", encoding="utf-8") as f:
        f.write(agent_memory)

    return reply

# ==================================
# 下面是 Flask API
# ==================================

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "Resume API is running"

@app.route("/resume", methods=["POST"])
def resume():
    data = request.get_json()
    content = data.get("content", "")

    if not content:
        return jsonify({"error": "缺少 content"}), 400

    answer = think_and_write_resume(content)
    return jsonify({"response": answer})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
