import os
from flask import Flask, request, jsonify, render_template_string
from groq import Groq

app = Flask(__name__)

# On prend la clé cachée dans Render, pas dans le code
CLE_GROQ = os.environ.get("GROQ_API_KEY", "")
client = Groq(api_key=CLE_GROQ) if CLE_GROQ else None

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Christian X</title>
<style>
body { font-family: Arial; background: #0f172a; color: white; margin: 0; padding: 15px; }
h1 { text-align: center; color: #22c55e; }
#chat { background: #1e293b; border-radius: 12px; padding: 15px; min-height: 300px; margin-bottom: 10px; }
.msg { margin: 10px 0; padding: 10px; border-radius: 10px; }
.user { background: #2563eb; text-align: right; }
.bot { background: #334155; }
input { width: 75%; padding: 12px; border-radius: 10px; border: none; }
button { width: 20%; padding: 12px; border-radius: 10px; border: none; background: #22c55e; color: white; font-weight: bold; }
</style>
</head>
<body>
<h1>🤖 Christian X</h1>
<div id="chat"><div class="msg bot">Salut ! Moi c'est Christian X, pose-moi une question.</div></div>
<input id="q" placeholder="Écris ta question...">
<button onclick="send()">Envoyer</button>
<script>
async function send(){
  let q = document.getElementById('q').value;
  if(!q) return;
  let chat = document.getElementById('chat');
  chat.innerHTML += '<div class="msg user">'+q+'</div>';
  document.getElementById('q').value = '';
  let r = await fetch('/ask', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({question: q})});
  let d = await r.json();
  chat.innerHTML += '<div class="msg bot">'+d.reponse+'</div>';
  chat.scrollTop = chat.scrollHeight;
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    question = data.get("question", "")
    if not client:
        return jsonify({"reponse": "Clé Groq non configurée sur Render."})
    try:
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "Tu es Christian X, un assistant sympa, simple, qui parle français facile, comme un grand frère. Tu réponds court et clair."},
                {"role": "user", "content": question}
            ]
        )
        return jsonify({"reponse": resp.choices[0].message.content})
    except Exception as e:
        return jsonify({"reponse": "Erreur : " + str(e)})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
