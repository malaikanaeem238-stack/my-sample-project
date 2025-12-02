from flask import Flask, render_template_string, request, jsonify



app = Flask(__name__)



html_code = """

<!DOCTYPE html>

<html>

<head>

    <title>Malaika Text-to-Text Chat Bot 🤖</title>

    <style>

        body { font-family: Arial, sans-serif; background: #f0f4ff; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }

        .chat-container { width: 420px; height: 600px; background: white; border-radius: 15px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); display: flex; flex-direction: column; }

        .header { background: #9333ea; color: white; padding: 15px; text-align: center; font-size: 18px; font-weight: bold; border-radius: 15px 15px 0 0; }

        .chat-box { flex: 1; padding: 10px; overflow-y: auto; background: #f9fafb; }

        .message { margin: 8px; padding: 10px; border-radius: 12px; max-width: 75%; }

        .user-message { background: #9333ea; color: white; margin-left: auto; }

        .bot-message { background: #e5e7eb; color: black; margin-right: auto; }

        .input-container { display: flex; padding: 10px; border-top: 1px solid #ddd; }

        .input-container input { flex: 1; padding: 10px; border-radius: 20px; border: 1px solid #ccc; outline: none; }

        .input-container button { margin-left: 8px; padding: 10px; border: none; border-radius: 50%; background: #9333ea; color: white; cursor: pointer; }

    </style>

</head>

<body>

    <div class="chat-container">

        <div class="header">🤖 Malaika Text-to-Text Bot</div>

        <div class="chat-box" id="chat-box"></div>

        <div class="input-container">

            <input type="text" id="user-input" placeholder="Type something...">

            <button onclick="sendMessage()">➤</button>

        </div>

    </div>



<script>

async function sendMessage() {

    const inputField = document.getElementById("user-input");

    const message = inputField.value.trim();

    if (!message) return;

    appendMessage(message, "user-message");

    inputField.value = "";



    const response = await fetch("/get", {

        method: "POST",

        headers: { "Content-Type": "application/json" },

        body: JSON.stringify({ message })

    });



    const data = await response.json();

    appendMessage(data.response, "bot-message");

}



function appendMessage(text, className) {

    const chatBox = document.getElementById("chat-box");

    const messageElement = document.createElement("div");

    messageElement.className = "message " + className;

    messageElement.innerText = text;

    chatBox.appendChild(messageElement);

    chatBox.scrollTop = chatBox.scrollHeight;

}

</script>

</body>

</html>

"""



@app.route("/")

def home():

    return render_template_string(html_code)



@app.route("/get", methods=["POST"])

def get_response():

    user_message = request.json.get("message", "").lower()



    # Simple rules for replies

    if "food" in user_message:

        reply = "I love eating Mango!"

    elif "color" in user_message:

        reply = "My favorite color is Blue."

    elif "name" in user_message:

        reply = "I am Malaika Text-to-Text Bot."

    elif "class" in user_message or "semester" in user_message:

        reply = "I am a BSCS student in the 7th semester."

    else:

        reply = "Sorry, I didn’t understand that."



    return jsonify({"response": reply})



if __name__ == "__main__":

    app.run(debug=True)