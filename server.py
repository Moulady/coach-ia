from flask import Flask, request, jsonify, send_from_directory
from agent import run_agent, run_agent_stream
from flask import Response
import os

app = Flask(__name__, static_folder="static")

conversation_history = []

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/chat", methods=["POST"])
def chat():
    global conversation_history
    
    data = request.get_json()
    user_message = data.get("message", "")

    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    try:
        response = run_agent(user_message, conversation_history)
        
        conversation_history.append({"role": "user", "content": user_message})
        conversation_history.append({"role": "assistant", "content": response})

        return jsonify({"response": response})
    
    except Exception as e:
        print(f"ERROR: {e}")
        return jsonify({"error": str(e)}), 500
    



@app.route("/chat/stream", methods=["POST"])
def chat_stream():
    global conversation_history

    data = request.get_json()
    user_message = data.get("message", "")

    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    def generate():
        full_response = ""
        try:
            for chunk in run_agent_stream(user_message, conversation_history):
                full_response += chunk
                yield chunk
        except Exception as e:
            print(f"ERROR: {e}")
            yield f"\n[Erreur: {e}]"
        finally:
            conversation_history.append({"role": "user", "content": user_message})
            conversation_history.append({"role": "assistant", "content": full_response})

    return Response(generate(), mimetype="text/plain")







@app.route("/reset", methods=["POST"])
def reset():
    global conversation_history
    conversation_history = []
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)