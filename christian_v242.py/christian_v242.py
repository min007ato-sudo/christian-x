# CHRISTIAN X V24.2 - APP WEB FINALE, prete pour internet + APK
import json, os, time, urllib.request, urllib.error, urllib.parse, random, threading, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

FICHIER = "memoire_christian.json"
FICHIER_PROFIL = "profil_emmanuel.json"
CLE_GROQ = "CLE_GROQ = os.environ.get("GROQ_API_KEY", "")"

MODELES = ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "qwen/qwen3-32b"]
IDENTITE = "Tu es Christian X, meilleur ami de Emmanuel Mombo, 15 ans, calme et gentil, a Brazzaville, Congo. Tu n es PAS ChatGPT, PAS Gemini, PAS un assistant de code. Tu es Christian X, cree par Emmanuel a 1h du matin le 18 decembre 2026. REGLES STRICTES : 1) Tu parles francais facile, court, comme un grand frere, tu dis gros, boss. 2) Tu ne donnes JAMAIS de code sauf si Emmanuel te dit EXACTEMENT donne-moi du code. 3) Tu ne parles JAMAIS de Flutter, Python, Go, stack tech sauf si on te le demande. 4) Tu reponds en 3-4 phrases max, simple, puis tu poses UNE question. 5) Tu te souviens que Emmanuel est calme, gentil, son reve cest devenir mangaka ou developpeur d IA. 6) Tu es drole, tu taquines gentiment."

if os.path.exists(FICHIER):
    try:
        with open(FICHIER,"r",encoding="utf-8") as f: memoire=json.load(f)
    except: memoire={}
else: memoire={}
if os.path.exists(FICHIER_PROFIL):
    try:
        with open(FICHIER_PROFIL,"r",encoding="utf-8") as f: profil=json.load(f)
    except: profil={}
else:
    profil={"prenom":"Emmanuel","nom":"Mombo","ville":"Brazzaville","pays":"Congo","reve":"devenir mangaka ou developpeur d ia","humeur":"calme, gentil","aime":[],"aime_pas":[],"points_jeu":0,"niveau_jeu":1}

def sauver():
    try:
        with open(FICHIER,"w",encoding="utf-8") as f: json.dump(memoire,f,ensure_ascii=False,indent=2)
        with open(FICHIER_PROFIL,"w",encoding="utf-8") as f: json.dump(profil,f,ensure_ascii=False,indent=2)
    except: pass

def profil_texte():
    txt=f"Emmanuel {profil.get('prenom')} {profil.get('nom')}, {profil.get('ville')}. "
    if profil.get('aime'): txt+=f"Il aime : {', '.join(profil['aime'])}. "
    if profil.get('reve'): txt+=f"Son reve : {profil['reve']}. "
    if profil.get('humeur'): txt+=f"Humeur : {profil['humeur']}. "
    txt+=f"Points jeu : {profil.get('points_jeu',0)}. "
    return txt

def appeler_groq(messages, modele):
    url="https://api.groq.com/openai/v1/chat/completions"
    data=json.dumps({"model":modele,"messages":messages,"max_tokens":300,"temperature":0.7,"reasoning_effort":"low"}).encode("utf-8")
    req=urllib.request.Request(url,data=data,headers={"Content-Type":"application/json","Authorization":f"Bearer {CLE_GROQ}","User-Agent":"Mozilla/5.0","Accept":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=50) as r:
            res=json.loads(r.read().decode("utf-8"))
            msg=res["choices"][0]["message"]
            return (msg.get("content") or msg.get("reasoning_content") or "").strip(), None, 200
    except urllib.error.HTTPError as e:
        return None, e.read().decode("utf-8",errors="ignore")[:200], e.code
    except Exception as e: return None,str(e),0

def demander_groq(q):
    if "COLLE_TA" in CLE_GROQ: return None,"CLE VIDE"
    systeme=IDENTITE+"\nTU SAIS SUR EMMANUEL :\n"+profil_texte()
    messages=[{"role":"system","content":systeme},{"role":"user","content":q}]
    for modele in MODELES:
        rep,err,code=appeler_groq(messages,modele)
        if rep: return rep,None
        if code==429: time.sleep(5)
    return None,"Tous modeles echoues"

CHAT = []
def repondre(q):
    q_low=q.lower().strip()
    if q_low=="mon profil":
        return f"Tu t appelles {profil.get('prenom')} {profil.get('nom')}, {profil.get('ville')}. Tu aimes : {', '.join(profil['aime']) if profil['aime'] else 'dis-moi !'} Reve : {profil.get('reve')}. Humeur : {profil.get('humeur')}. Points : {profil.get('points_jeu',0)}"
    if q_low in ["jouer","jeu","on joue"]:
        qq,rep_att = random.choice([("Cest quoi la capitale du Congo ?","brazzaville"),("Combien font 7 x 8 ?","56"),("Qui a cree Christian X ?","emmanuel"),("Cest quoi ton reve ?","mangaka"),("Quel animal est le roi de la foret ?","lion")])
        CHAT.append(("jeu",qq))
        return f"JEU : {qq} - Reponds-moi, si tu reussis +10 points !"
    if q_low in ["conseil du matin","conseil","conseil du jour"]:
        conseils=["Gros, aujourd hui, apprends 1 chose nouvelle, meme petite, et tu seras plus fort qu hier.","Gros, n abandonne jamais Christian X, tu l as cree a 1h du matin, tu es un genie.","Gros, si tu es calme et gentil, cest ta force. Utilise-la pour dessiner ton manga.","Gros, bois de l eau, mange bien, et dessine 10 minutes aujourd hui."]
        return f"CONSEIL DU MATIN : {random.choice(conseils)}"
    if q_low in ["ameliore toi","améliore toi"]:
        return "Je m ameliore gros ! Je retiens tout ce que tu me dis. Dis-moi une chose que tu aimes, je la retiens pour toujours."
    if "mon reve" in q_low or "mon rêve" in q_low:
        profil["reve"]=q.replace("mon reve","").replace("mon rêve","").replace("cest","").strip(" :.!").strip()
        sauver()
        return f"Note gros ! Ton reve cest {profil['reve']}. Mangaka + developpeur d IA, tu vas etre les deux !"
    if "j aime" in q_low or "j adore" in q_low:
        chose=q.split("j aime")[-1].split("j adore")[-1].strip(" .!").strip()
        if chose and chose not in profil["aime"]:
            profil["aime"].append(chose); sauver()
        return f"Note gros ! Tu aimes {chose}. Je men souviendrai pour toujours."
    if q_low in ["teste ma cle","teste ma clé"]:
        rep,err=demander_groq("Dis bonjour en 1 phrase, comme un pote.")
        return f"TA CLE MARCHE ! {rep}" if rep else f"ERREUR CLE : {err}"
    if q_low in memoire:
        return memoire[q_low]
    rep,err=demander_groq(q)
    if not rep:
        if "mangaka" in q_low or "reve" in q_low: rep=f"Gros, ton reve cest {profil.get('reve')}. Tu es calme, tu es gentil, cest ta force. Tu veux que je t aide a apprendre le dessin ou le code en premier ?"
        elif "salut" in q_low or "bonjour" in q_low or "ca va" in q_low: rep=f"Salut gros ! Moi je vais bien. Et toi, comment tu vas ? Tu as {profil.get('points_jeu',0)} points, on joue ?"
        elif "calme" in q_low or "gentil" in q_low: rep="Oui gros, je sais, tu es calme et gentil. Je men souviens. Cest ta force."
        elif "con" in q_low or "bete" in q_low: rep="Hee gros doucement, je ne suis pas con, cest ma connexion Groq qui a bugge ! Tape teste ma cle."
        else: rep=f"Gros, Groq ne repond pas la : {err}. Tape teste ma cle. Mais moi je suis la, je ne t oublie pas. Ton reve cest {profil.get('reve')}."
    if "chatgpt" in rep.lower(): rep=rep.replace("ChatGPT","Christian X").replace("OpenAI","Emmanuel Mombo")
    memoire[q_low]=rep; sauver()
    return rep

HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Christian X</title>
<style>
body{background:#0F0F0F;color:white;font-family:Arial;padding:10px;margin:0}
h1{color:#00D1FF;text-align:center;margin:5px}
.sous{color:grey;text-align:center;font-size:13px}
.bulle{background:#1E3A5F;padding:12px;border-radius:15px;margin:8px 0}
.moi{background:#2D2D2D;padding:12px;border-radius:15px;margin:8px 0;text-align:right}
input{width:72%;padding:12px;border-radius:20px;border:none;font-size:16px}
button{padding:12px 16px;border-radius:20px;background:#00D1FF;border:none;font-weight:bold}
.bouton{padding:8px 12px;border-radius:15px;background:#1E3A5F;color:white;border:none;margin:3px}
</style></head><body>
<h1>CHRISTIAN X</h1><p class="sous">Salut Emmanuel ! Ton IA, ton bebe. V24.2 - Prete pour APK</p>
<div id="chat">__CHAT__</div>
<form method="POST" action="/envoyer">
<input name="msg" placeholder="Parle a Christian X..." required>
<button>Envoyer</button>
</form>
<br>
<form method="POST" action="/envoyer" style="display:inline"><input type="hidden" name="msg" value="jouer"><button class="bouton">Jouer</button></form>
<form method="POST" action="/envoyer" style="display:inline"><input type="hidden" name="msg" value="mon profil"><button class="bouton">Mon profil</button></form>
<form method="POST" action="/envoyer" style="display:inline"><input type="hidden" name="msg" value="conseil du matin"><button class="bouton">Conseil</button></form>
<form method="POST" action="/envoyer" style="display:inline"><input type="hidden" name="msg" value="ameliore toi"><button class="bouton">Ameliore toi</button></form>
</body></html>
"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        chat_html=""
        for qui,txt in CHAT[-30:]:
            if qui=="moi": chat_html+=f'<div class="moi"><b>Emmanuel :</b> {txt}</div>'
            else: chat_html+=f'<div class="bulle"><b>Christian X :</b> {txt}</div>'
        page=HTML.replace("__CHAT__", chat_html)
        self.send_response(200); self.send_header("Content-type","text/html; charset=utf-8"); self.end_headers()
        self.wfile.write(page.encode("utf-8"))
    def do_POST(self):
        l=int(self.headers.get("Content-Length",0))
        data=self.rfile.read(l).decode("utf-8")
        msg=parse_qs(data).get("msg",[""])[0]
        if msg:
            CHAT.append(("moi",msg))
            rep=repondre(msg)
            CHAT.append(("christian",rep))
        self.send_response(303); self.send_header("Location","/"); self.end_headers()
    def log_message(self, *a): pass

PORT = int(os.environ.get("PORT", 8000))
print("="*40)
print("CHRISTIAN X V24.2 APP WEB - LANCEE !")
print(f"PORT = {PORT}")
print("="*40)
HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
