import os
from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

# Configurações do ambiente
API_URL = os.getenv("EVOLUTION_API_URL")
API_KEY = os.getenv("EVOLUTION_API_KEY")
INSTANCE = os.getenv("INSTANCE_NAME")

HEADERS = {
    "apikey": API_KEY,
    "Content-Type": "application/json"
}

# Orion CDIO - Script Humanista & Neuroestético
SCRIPTS = {
    "WELCOME": """Olá, seja bem-vindo ao ambiente de atendimento digital da *FAC Engenharia*. É um prazer recebê-lo em nosso espaço de inovação e excelência técnica. 🏛️

Para que possamos iniciar este diálogo com total segurança e transparência, em conformidade com a *Lei Geral de Proteção de Dados (LGPD)*, solicitamos sua autorização para o tratamento das informações compartilhadas durante este atendimento. Sua privacidade é o nosso alicerce.

*Como deseja prosseguir?*

1️⃣ — ✅ *Autorizo e desejo iniciar*
2️⃣ — ℹ️ *Desejo ler a Política de Privacidade*
3️⃣ — ❌ *Não autorizo no momento*""",

    "MENU": """Agradecemos pela confiança. Como posso ser útil para sua operação hoje? Selecione a área desejada para que eu possa direcionar nossa inteligência ao seu encontro:

1️⃣ — 💼 *Comercial & Orçamentos* (Novos projetos e parcerias)
2️⃣ — ⚙️ *Engenharia & Consultoria* (Suporte técnico e especificações)
3️⃣ — 🚚 *Logística & Distribuição* (Stauff, Danfoss, Aignep e IMI)
4️⃣ — 🛠️ *Serviços & Manutenção* (Status de OS e preventivas)
5️⃣ — 📖 *Sobre a FAC* (Conheça nossa trajetória e portfólio 2025)

_Ou, se preferir, descreva brevemente sua necessidade e eu cuidarei de tudo._""",

    "ENG": """Excelente escolha. Você está no canal de *Engenharia & Consultoria*. 📐

Nossa inteligência está processando os dados técnicos de vanguarda para auxiliá-lo. Você busca informações sobre dimensionamento de sistemas, conformidade normativa ou gostaria de agendar uma reunião com um de nossos especialistas?""",

    "DECLINE": "Entendemos perfeitamente. Respeitamos sua privacidade e a conversa foi encerrada. Caso mude de ideia, basta enviar uma nova mensagem. Tenha um excelente dia! 🤝",
    
    "POLICY": "Nossa Política de Privacidade garante que seus dados sejam usados exclusivamente para atendimento técnico e comercial, sem compartilhamento com terceiros não autorizados. Deseja autorizar agora?\n\n1️⃣ — Sim, autorizo."
}

# Simulação de Estado (Em produção, usar Redis ou SQLite)
user_states = {}

def send_message(remoteJid, text, delay=2000):
    url = f"{API_URL}/message/sendText/{INSTANCE}"
    payload = {
        "number": remoteJid.split('@')[0],
        "text": text,
        "options": {
            "delay": delay,
            "presence": "composing"
        }
    }
    requests.post(url, headers=HEADERS, data=json.dumps(payload, ensure_ascii=False).encode('utf-8'))

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    event = data.get("event")
    
    if event == "messages.upsert":
        message = data.get("data", {}).get("message", {})
        key = data.get("data", {}).get("key", {})
        from_me = key.get("fromMe")
        remote_jid = key.get("remoteJid")
        
        if from_me:
            return jsonify({"status": "ignored"}), 200

        text = message.get("conversation") or message.get("extendedTextMessage", {}).get("text", "")
        if not text:
            return jsonify({"status": "no_text"}), 200

        state = user_states.get(remote_jid, "START")

        if state == "START":
            send_message(remote_jid, SCRIPTS["WELCOME"])
            user_states[remote_jid] = "AWAITING_LGPD"
        
        elif state == "AWAITING_LGPD":
            if text == "1":
                send_message(remote_jid, SCRIPTS["MENU"])
                user_states[remote_jid] = "MAIN_MENU"
            elif text == "2":
                send_message(remote_jid, SCRIPTS["POLICY"])
            elif text == "3":
                send_message(remote_jid, SCRIPTS["DECLINE"])
                user_states[remote_jid] = "START"
            else:
                send_message(remote_jid, "Por favor, selecione uma das opções acima (1, 2 ou 3) para prosseguirmos com segurança. 🛡️")

        elif state == "MAIN_MENU":
            if text == "1":
                send_message(remote_jid, "💼 *Setor Comercial*\n\nPor favor, envie sua lista de materiais ou descreva sua necessidade de orçamento. Um especialista entrará em contato em breve. 📉")
            elif text == "2":
                send_message(remote_jid, SCRIPTS["ENG"])
            elif text == "3":
                send_message(remote_jid, "🚚 *Logística & Distribuição*\n\nPara rastrear sua entrega ou solicitar novos componentes (Stauff/Danfoss), informe o número do pedido. 📦")
            elif text == "4":
                send_message(remote_jid, "🛠️ *Serviços & Manutenção*\n\nInforme o número da sua Ordem de Serviço (OS) para consulta imediata de status. 🔧")
            elif text == "5":
                send_message(remote_jid, "📖 *Portfólio FAC 2025*\n\nEstamos preparando o envio do nosso portfólio completo em PDF para este canal. Um momento... ⏳")
            else:
                send_message(remote_jid, "Entendido. Nossa inteligência está processando sua mensagem e um consultor humano poderá intervir para auxiliar em sua necessidade específica. 🧠")

    return jsonify({"status": "success"}), 200

if __name__ == '__main__':
    port = int(os.getenv("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
