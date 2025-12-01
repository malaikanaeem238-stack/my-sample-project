import subprocess
import sys
import os

# =====================
# Auto install required packages
# =====================
def install(package):
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
except ImportError:
    print("Installing transformers...")
    install("transformers")
    from transformers import AutoModelForCausalLM, AutoTokenizer

try:
    import torch
except ImportError:
    print("Installing torch CPU version...")
    install("torch --index-url https://download.pytorch.org/whl/cpu")
    import torch

try:
    from flask import Flask, render_template_string, request, jsonify
except ImportError:
    print("Installing flask...")
    install("flask")
    from flask import Flask, render_template_string, request, jsonify

# =====================
# Personal Info
# =====================
user_info = {
    "name": "Malaika Naeem",
    "degree": "BSCS",
    "semester": "7th semester",
    "institute": "LCWU",
    "birthday": "5 December 2004",
    "favorite_color": "pink",
    "hobby": ["movies", "dramas", "games"],
    "favorite_subject": "math",
    "siblings": 3
}

# =====================
# Load Model
# =====================
print("Loading model... (first time may take a while, internet required)")
MODEL_NAME = "microsoft/DialoGPT-small"
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)
print("Model loaded. Web chatbot ready!")

# =====================
# Flask App
# =====================
app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Malaika's Chatbot 💖</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body { font-family: Arial, sans-serif; max-width:700px; margin:auto; padding:20px; background:#fdf6f0;}
#chat { border:1px solid #ddd; padding:10px; height:60vh; overflow:auto; background:white; border-radius:12px;}
.msg { margin:8px 0; padding:10px 14px; border-radius:20px; display:inline-block; max-width:70%; word-wrap: break-word;}
.user { background:#4a90e2; color:white; float:right; clear:both;}
.bot { background:#eee; color:black; float:left; clear:both;}
input[type=text]{width:80%;padding:10px 12px; border-radius:8px; border:1px solid #ccc;} 
button{padding:10px 16px; border-radius:8px; border:none; background:#4a90e2; color:white; cursor:pointer;}
button:hover{background:#357ABD;}
.clearfix::after { content: ""; clear: both; display: table; }
</style>
</head>
<body>
<h2>Malaika's Personal Chatbot 💖</h2>
<div id="chat"></div>
<div style="margin-top:10px;">
<input id="msg" type="text" placeholder="Type your message..." autofocus>
<button onclick="send()">Send</button>
</div>
<script>
let history = [];
function append(text, who) {
  const chat = document.getElementById("chat");
  const div = document.createElement("div");
  div.className = "msg " + who + " clearfix";
  div.innerText = text;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}
async function send(){
  const input = document.getElementById("msg");
  const text = input.value.trim();
  if(!text) return;
  append(text,"user");
  input.value="";
  const res = await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:text,history:history})});
  const data = await res.json();
  append(data.reply,"bot");
  history.push(text);
  history.push(data.reply);
}
document.getElementById("msg").addEventListener("keydown",function(e){
  if(e.key==="Enter") send();
});
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_input = data.get("message","")
    history = data.get("history", [])

    lower_input = user_input.lower()
    # Personal info responses
    if "your name" in lower_input or "who are you" in lower_input:
        return jsonify({"reply": f"My name is {user_info['name']}."})
    elif "degree" in lower_input:
        return jsonify({"reply": f"I am pursuing {user_info['degree']}."})
    elif "semester" in lower_input:
        return jsonify({"reply": f"I am in my {user_info['semester']}."})
    elif "institute" in lower_input or "college" in lower_input or "university" in lower_input:
        return jsonify({"reply": f"I study at {user_info['institute']}."})
    elif "birthday" in lower_input or "born" in lower_input:
        return jsonify({"reply": f"My birthday is on {user_info['birthday']}."})
    elif "favorite color" in lower_input or "favourite color" in lower_input:
        return jsonify({"reply": f"My favorite color is {user_info['favorite_color']}."})
    elif "hobby" in lower_input or "like to do" in lower_input:
        hobbies = ', '.join(user_info['hobby'])
        return jsonify({"reply": f"I enjoy {hobbies}."})
    elif "favorite subject" in lower_input or "favourite subject" in lower_input:
        return jsonify({"reply": f"My favorite subject is {user_info['favorite_subject']}."})
    elif "siblings" in lower_input or "brother" in lower_input or "sister" in lower_input:
        return jsonify({"reply": f"I have {user_info['siblings']} siblings."})

    # Normal chat using transformers
    new_user_input_ids = tokenizer.encode(user_input + tokenizer.eos_token, return_tensors="pt").to(device)
    if history:
        bot_input_ids = torch.cat([tokenizer.encode(h + tokenizer.eos_token, return_tensors="pt").to(device) for h in history] + [new_user_input_ids], dim=-1)
    else:
        bot_input_ids = new_user_input_ids

    chat_history_ids = model.generate(
        bot_input_ids,
        max_length=bot_input_ids.shape[1]+50,
        pad_token_id=tokenizer.eos_token_id,
        do_sample=True,
        top_p=0.95,
        top_k=50,
        temperature=0.7,
    )
    reply = tokenizer.decode(chat_history_ids[:, bot_input_ids.shape[1]:][0], skip_special_tokens=True)
    return jsonify({"reply": reply})

# =====================
# Run App
# =====================
if __name__ == "__main__":
    print("Open this URL in browser: http://127.0.0.1:5000")
    app.run(debug=False)
