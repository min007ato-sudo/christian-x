import os
from flask import Flask, request, jsonify, render_template_string
from groq import Groq

app = Flask(__name__)

CLE_GROQ = os.environ.get("GROQ_API_KEY", "")
client = Groq(api_key=CLE_GROQ) if CLE_GROQ else None

# Liste des modèles, dans l'ordre. Il essaie le 1er, si ça rate il essaie le 2e, etc.
MODELES = [
    "llama-3.1-8b-instant",
    "llama-3.3-70b-versatile",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "qwen/qwen3-32b",
]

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

def demander_a_groq(question):
    # Essaie chaque modèle jusqu'à ce que un marche
    derniere_erreur = ""
    for modele in MODELES:
        try:
            resp = client.chat.completions.create(
                model=modele,
                messages=[
                    {"role": "system", "content": "Tu es Christian X, un assistant sympa, simple, qui parle français facile, comme un grand frère. Tu réponds court et clair. Si tu ne connais pas un modèle, tu proposes toujours une alternative."},
                    {"role": "user", "content": question}
                ]
            )
            return resp.choices[0].message.content
        except Exception as e:
            derniere_erreur = str(e)
            print(f"Modèle {modele} raté, j'essaie le suivant... Erreur: {e}")
            continue
    return "Désolé, tous les modèles sont indisponibles pour le moment. Réessaie dans quelques minutes. Erreur : " + derniere_erreur

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    question = data.get("question", "")
    if not client:
        return jsonify({"reponse": "Clé Groq non configurée sur Render."})
    reponse = demander_a_groq(question)
    return jsonify({"reponse": reponse})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
