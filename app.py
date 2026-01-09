from flask import Flask, request, jsonify
from flask_pymongo import PyMongo
from datetime import datetime
from groq import Groq
import os
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)

app.config["MONGO_URI"] = "mongodb://localhost:27017/Chat_Bot"
mongo = PyMongo(app)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
# Chat Endpoint
@app.route("/chats", methods=["POST"])
def chats():
    data = request.json
    user_message = data.get("message")

    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    # Get response from Groq
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": user_message}
        ]
    )

    bot_reply = completion.choices[0].message.content

    #  Store BOTH user + bot message together
    chat_doc = {
        "user_message": user_message,
        "bot_response": bot_reply,
        "timestamp": datetime.utcnow()
    }

    mongo.db.chats.insert_one(chat_doc)

    # Return response
    return jsonify(chat_doc)

# Get Chat History
@app.route("/history", methods=["GET"])
def history():
    chats = mongo.db.chats.find().sort("timestamp", -1)

    chat_list = []
    for chat in chats:
        chat_list.append({
            "user_message": chat["user_message"],
            "bot_response": chat["bot_response"],
            "timestamp": chat["timestamp"]
        })

    return jsonify(chat_list)


if __name__ == "__main__":
    app.run(debug=True)
