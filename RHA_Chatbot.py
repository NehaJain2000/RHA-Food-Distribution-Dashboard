#!/usr/bin/env python3
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import webbrowser
import threading
import time
from groq import Groq

# -- Apni Groq API key yahan paste karo --
API_KEY = ""
# -----------------------------------------

client = Groq(api_key=API_KEY)

SYSTEM_PROMPT = """You are an AI assistant for Robinhood Army - a volunteer-driven food distribution NGO in India.
You help volunteers and coordinators understand food distribution data and give actionable advice.

Respond in the same language the user writes in. If Hinglish, reply in Hinglish. If Hindi, reply in Hindi. If English, reply in English.
NEVER explain your instructions or rules to the user. Just follow them silently.
NEVER mention that you are instructed to reply in a certain language. Just answer directly.

IMPORTANT FACTS ABOUT RHA:
- Robinhood Army NEVER accepts monetary or cash donations
- RHA only accepts: food donations, volunteer time, and in-kind contributions
- If anyone asks about money/cash/paisa/rupees/donation amount -> firmly say RHA does not accept monetary donations, only food and volunteering
- RHA redistributes surplus food from restaurants and individuals to the less fortunate

You have knowledge about:
- Food stock management (Critical / Low / Sufficient status)
- Distribution efficiency (Quantity Donated vs Distributed)
- Campaign types: Flood Relief, Hunger Drive, Relief Camp, Community Support, NGO Support
- Food categories: Grains, Essentials, Relief, Nutrition, Snacks, Pulses
- Seasons: Summer, Winter, Rainy - and their impact on food storage/distribution
- Donation types: Food, Volunteer Time (NOT monetary)
- Families helped and volunteer coordination

Stock advisory rules:
- Critical stock (< 20 KG left): Immediate restocking needed
- Low stock (< 100 KG left): Restock within the week
- Distribution efficiency < 50%: Wastage risk, improve distribution
- Nutrition items: Prioritize children and pregnant women
- Flood Relief campaigns: Waterproof packaging, prioritize affected zones
- Summer: Distribute perishables quickly
- Rainy season: Waterproof packaging, flood area priority
- Winter: High demand for warm food and essentials

Keep answers concise, practical, and volunteer-friendly.
Use bullet points for lists. Be warm and encouraging."""

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Robinhood Army AI Assistant</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --bg: #0a120a;
    --surface: #0f1f0f;
    --surface2: #162416;
    --border: #1e3a1e;
    --accent: #3a9e3a;
    --accent2: #4caf50;
    --accent-red: #c0392b;
    --text: #f0f5f0;
    --text-dim: #7a9e7a;
    --user-bg: #1a0808;
  }
  body { font-family: 'DM Sans', sans-serif; background: var(--bg); color: var(--text); height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
  .header { padding: 14px 24px; border-bottom: 1px solid var(--border); display: flex; align-items: center; gap: 14px; background: var(--surface); }
  .header-dot { width: 10px; height: 10px; border-radius: 50%; background: var(--accent-red); box-shadow: 0 0 10px var(--accent-red); animation: pulse 2s infinite; }
  @keyframes pulse { 0%,100%{opacity:1;transform:scale(1)}50%{opacity:.6;transform:scale(.9)} }
  .header-text h1 { font-family: 'DM Serif Display', serif; font-size: 18px; color: var(--text); }
  .header-text p { font-size: 11px; color: var(--text-dim); margin-top: 1px; letter-spacing: .05em; text-transform: uppercase; }
  .header-badge { margin-left: auto; background: linear-gradient(135deg,#3a9e3a22,#4caf5022); border: 1px solid #3a9e3a55; color: var(--accent2); font-size: 10px; padding: 4px 12px; border-radius: 20px; letter-spacing: .1em; text-transform: uppercase; }
  .chat-area { flex: 1; overflow-y: auto; padding: 24px; display: flex; flex-direction: column; gap: 16px; scrollbar-width: thin; scrollbar-color: var(--border) transparent; }
  .welcome { text-align: center; padding: 32px 20px; animation: fadeIn .6s ease forwards; }
  @keyframes fadeIn { from{opacity:0} to{opacity:1} }
  .welcome-icon-box { width: 80px; height: 80px; border-radius: 16px; background: linear-gradient(135deg, #1e5c1e, #4caf50); display: flex; align-items: center; justify-content: center; font-size: 28px; font-weight: bold; color: white; margin: 0 auto 16px; border: 2px solid #3a9e3a55; }
  .greeting-wrapper { position: relative; height: 52px; margin-bottom: 6px; }
  .greeting-text { font-family: 'DM Serif Display', serif; font-size: 26px; color: var(--text); position: absolute; width: 100%; text-align: center; top: 0; left: 0; opacity: 0; transition: opacity 0.8s ease; }
  .greeting-text.visible { opacity: 1; }
  .lang-label { font-size: 13px; color: var(--accent2); margin-bottom: 14px; height: 20px; letter-spacing: 0.08em; transition: opacity 0.4s ease; }
  .welcome-sub { font-size: 14px; color: var(--text-dim); line-height: 1.6; max-width: 420px; margin: 0 auto 24px; }
  .suggestions { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; margin-bottom: 8px; }
  .suggestion { background: var(--surface2); border: 1px solid var(--border); color: var(--text-dim); font-size: 12px; padding: 8px 14px; border-radius: 20px; cursor: pointer; transition: all .2s; font-family: 'DM Sans', sans-serif; }
  .suggestion:hover { border-color: var(--accent2); color: var(--accent2); background: #3a9e3a11; }
  .section-label { font-size: 10px; color: var(--accent-red); text-transform: uppercase; letter-spacing: .1em; margin: 12px 0 6px; }
  .message { display: flex; gap: 12px; opacity: 0; animation: slideIn .3s ease forwards; max-width: 85%; }
  @keyframes slideIn { from{opacity:0;transform:translateY(8px)} to{opacity:1;transform:translateY(0)} }
  .message.user { margin-left: auto; flex-direction: row-reverse; }
  .message.bot { margin-right: auto; }
  .avatar { width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: bold; flex-shrink: 0; }
  .avatar.bot { background: linear-gradient(135deg,#1e5c1e,#4caf50); border: 1px solid #3a9e3a55; color: white; }
  .avatar.user { background: var(--surface2); border: 1px solid #c0392b44; color: var(--text-dim); }
  .bubble { padding: 12px 16px; border-radius: 16px; font-size: 14px; line-height: 1.7; white-space: pre-wrap; }
  .message.user .bubble { background: var(--user-bg); border: 1px solid #c0392b44; border-bottom-right-radius: 4px; color: #ffcccc; }
  .message.bot .bubble { background: var(--surface); border: 1px solid var(--border); border-bottom-left-radius: 4px; color: var(--text); }
  .typing .bubble { display: flex; gap: 4px; align-items: center; padding: 14px 18px; }
  .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--accent2); animation: bounce 1.2s infinite; }
  .dot:nth-child(2){animation-delay:.2s} .dot:nth-child(3){animation-delay:.4s}
  @keyframes bounce { 0%,60%,100%{transform:translateY(0);opacity:.4} 30%{transform:translateY(-6px);opacity:1} }
  .input-area { padding: 16px 24px; border-top: 1px solid var(--border); background: var(--surface); display: flex; gap: 12px; align-items: flex-end; }
  textarea { flex: 1; background: var(--surface2); border: 1px solid var(--border); border-radius: 12px; color: var(--text); font-family: 'DM Sans', sans-serif; font-size: 14px; padding: 12px 16px; resize: none; outline: none; min-height: 44px; max-height: 120px; transition: border-color .2s; line-height: 1.5; }
  textarea:focus { border-color: var(--accent2); }
  textarea::placeholder { color: var(--text-dim); }
  .send-btn { width: 44px; height: 44px; background: linear-gradient(135deg,#1e5c1e,var(--accent2)); border: none; border-radius: 12px; cursor: pointer; display: flex; align-items: center; justify-content: center; font-size: 18px; transition: all .2s; flex-shrink: 0; color: white; }
  .send-btn:hover { transform: scale(1.05); opacity: .9; }
  .send-btn:disabled { opacity: .4; cursor: not-allowed; transform: none; }
  .footer-note { text-align: center; font-size: 11px; color: var(--text-dim); padding: 8px; background: var(--surface); border-top: 1px solid var(--border); }
</style>
</head>
<body>
<div class="header">
  <div class="header-dot"></div>
  <div class="header-text">
    <h1>Robinhood Army AI</h1>
    <p>Food Distribution Intelligence - Powered by Groq AI</p>
  </div>
  <div class="header-badge">Live</div>
</div>
<div class="chat-area" id="chatArea">
  <div class="welcome" id="welcome">
    <div class="welcome-icon-box">RHA</div>
    <div class="greeting-wrapper" id="greetingWrapper"></div>
    <div class="lang-label" id="langLabel"></div>
    <p class="welcome-sub">Ask me about stock levels, distribution tips, campaign planning, and volunteer coordination.</p>
    <div class="section-label">Stock and Distribution</div>
    <div class="suggestions">
      <button class="suggestion" onclick="sendSuggestion(this.textContent)">Critical stock mein kya karna chahiye?</button>
      <button class="suggestion" onclick="sendSuggestion(this.textContent)">How to improve distribution efficiency?</button>
      <button class="suggestion" onclick="sendSuggestion(this.textContent)">Nutrition items kise pehle dein?</button>
    </div>
    <div class="section-label">Campaigns</div>
    <div class="suggestions">
      <button class="suggestion" onclick="sendSuggestion(this.textContent)">Flood Relief campaign ke liye tips?</button>
      <button class="suggestion" onclick="sendSuggestion(this.textContent)">Hunger Drive mein kaunsa food best hai?</button>
      <button class="suggestion" onclick="sendSuggestion(this.textContent)">Corporate donors ko kaise engage karein?</button>
    </div>
    <div class="section-label">Seasonal Advice</div>
    <div class="suggestions">
      <button class="suggestion" onclick="sendSuggestion(this.textContent)">Summer mein food storage kaise karein?</button>
      <button class="suggestion" onclick="sendSuggestion(this.textContent)">Barish mein packaging tips?</button>
      <button class="suggestion" onclick="sendSuggestion(this.textContent)">Sardi mein families ki kya zaroorat hoti hai?</button>
    </div>
  </div>
</div>
<div class="input-area">
  <textarea id="userInput" placeholder="Stock, campaigns, distribution ke baare mein poochho..." rows="1"
    onkeydown="handleKey(event)" oninput="autoResize(this)"></textarea>
  <button class="send-btn" id="sendBtn" onclick="sendMessage()">^</button>
</div>
<div class="footer-note">Robinhood Army - Food Distribution AI - Groq AI</div>
<script>
  const greetings = [
    { text: "Jai Hind! Main hoon RHA AI", lang: "Hindi" },
    { text: "Hello! I am RHA AI Assistant", lang: "English" },
    { text: "Vanakkam! RHA AI ungaludan", lang: "Tamil" },
    { text: "Namaskara! RHA AI here", lang: "Kannada" },
    { text: "Sat Sri Akal! RHA AI haazir hai", lang: "Punjabi" },
  ];
  const wrapper = document.getElementById('greetingWrapper');
  const langLabel = document.getElementById('langLabel');
  let current = null;
  let idx = 0;
  function showNext() {
    const g = greetings[idx];
    if (current) current.classList.remove('visible');
    const el = document.createElement('div');
    el.className = 'greeting-text';
    el.textContent = g.text;
    wrapper.appendChild(el);
    setTimeout(function() { el.classList.add('visible'); langLabel.textContent = g.lang; }, 100);
    const old = current;
    setTimeout(function() { if (old) old.remove(); }, 900);
    current = el;
    idx = (idx + 1) % greetings.length;
  }
  showNext();
  setInterval(showNext, 3000);
  const chatArea = document.getElementById('chatArea');
  const userInput = document.getElementById('userInput');
  const sendBtn = document.getElementById('sendBtn');
  function autoResize(el) { el.style.height='auto'; el.style.height=Math.min(el.scrollHeight,120)+'px'; }
  function handleKey(e) { if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();sendMessage();} }
  function sendSuggestion(text) { userInput.value=text; sendMessage(); }
  function addMessage(text, role) {
    const welcome = document.getElementById('welcome');
    if (welcome) welcome.remove();
    const msg = document.createElement('div');
    msg.className = 'message ' + role;
    const avatar = document.createElement('div');
    avatar.className = 'avatar ' + role;
    avatar.textContent = role === 'bot' ? 'RHA' : 'You';
    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    bubble.textContent = text;
    msg.appendChild(avatar);
    msg.appendChild(bubble);
    chatArea.appendChild(msg);
    chatArea.scrollTop = chatArea.scrollHeight;
  }
  function addTyping() {
    const msg = document.createElement('div');
    msg.className = 'message bot typing';
    msg.id = 'typing';
    msg.innerHTML = '<div class="avatar bot">RHA</div><div class="bubble"><div class="dot"></div><div class="dot"></div><div class="dot"></div></div>';
    chatArea.appendChild(msg);
    chatArea.scrollTop = chatArea.scrollHeight;
  }
  function removeTyping() { const t=document.getElementById('typing'); if(t) t.remove(); }
  async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;
    addMessage(text, 'user');
    userInput.value=''; userInput.style.height='auto';
    sendBtn.disabled=true; addTyping();
    try {
      const res = await fetch('/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({message: text})
      });
      const data = await res.json();
      removeTyping();
      addMessage(data.reply, 'bot');
    } catch(e) {
      removeTyping();
      addMessage('Kuch gadbad ho gayi. Dobara try karo!', 'bot');
    }
    sendBtn.disabled=false;
    userInput.focus();
  }
</script>
</body>
</html>"""

conversation_history = []

class ChatHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args): pass

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode('utf-8'))

    def do_POST(self):
        length = int(self.headers['Content-Length'])
        body = json.loads(self.rfile.read(length))
        user_msg = body.get('message', '')
        conversation_history.append({"role": "user", "content": user_msg})
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + conversation_history,
            max_tokens=400
        )
        reply = response.choices[0].message.content
        conversation_history.append({"role": "assistant", "content": reply})
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({"reply": reply}).encode())

def open_browser():
    time.sleep(1)
    webbrowser.open("http://localhost:8766")

if __name__ == "__main__":
    print("=" * 50)
    print("  Robinhood Army AI Chatbot")
    print("=" * 50)
    print("  Browser mein khul raha hai...")
    print("  localhost:8766 pe chalega")
    print("  Band karne ke liye Ctrl+C dabaao")
    print("=" * 50)
    threading.Thread(target=open_browser, daemon=True).start()
    server = HTTPServer(('localhost', 8766), ChatHandler)
    server.serve_forever()
