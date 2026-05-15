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

def log_event(remote_jid, direction, message):
    print(f"[{remote_jid}] {direction}: {message}")

def send_message(remote_jid, text, delay=2000):
    log_event(remote_jid, "OUT", text)
    url = f"{API_URL}/message/sendText/{INSTANCE}"
    payload = {
        "number": remote_jid.split('@')[0],
        "text": text,
        "options": {
            "delay": delay,
            "presence": "composing"
        }
    }
    try:
        response = requests.post(url, headers=HEADERS, data=json.dumps(payload, ensure_ascii=False).encode('utf-8'))
        print(f"Response: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Error sending message: {e}")

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    print(f"Received Webhook: {json.dumps(data)}")
    event = data.get("event")
    
    if event == "messages.upsert":
        message_data = data.get("data", {})
        message = message_data.get("message", {})
        key = message_data.get("key", {})
        from_me = key.get("fromMe")
        remote_jid = key.get("remoteJid")
        
        if from_me:
            return jsonify({"status": "ignored"}), 200

        text = message.get("conversation") or message.get("extendedTextMessage", {}).get("text", "")
        # Suporte para resposta de botões/listas
        if not text:
            buttons_resp = message.get("buttonsResponseMessage", {}).get("selectedButtonId")
            list_resp = message.get("listResponseMessage", {}).get("title")
            text = buttons_resp or list_resp or ""

        if not text:
            return jsonify({"status": "no_text"}), 200

        log_event(remote_jid, "IN", text)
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
                send_message(remote_jid, "💼 *Setor Comercial*\n\nPor favor, descreva detalhadamente sua necessidade ou anexe sua lista de materiais aqui mesmo. Um especialista comercial irá analisar sua demanda. 📉")
                user_states[remote_jid] = "AWAITING_COMMERCIAL"
            elif text == "2":
                send_message(remote_jid, SCRIPTS["ENG"])
                user_states[remote_jid] = "AWAITING_ENG"
            elif text == "3":
                send_message(remote_jid, "🚚 *Logística & Distribuição*\n\nPara rastrear sua entrega ou solicitar componentes (Stauff/Danfoss/Aignep), por favor informe o *Número do Pedido* ou a *Nota Fiscal*. 📦")
                user_states[remote_jid] = "AWAITING_LOGISTICS"
            elif text == "4":
                send_message(remote_jid, "🛠️ *Serviços & Manutenção*\n\nEntendido. Por favor, informe o número da sua *Ordem de Serviço (OS)* para que eu possa localizar o status atual em nossa base. 🔧")
                user_states[remote_jid] = "AWAITING_OS"
            elif text == "5":
                send_message(remote_jid, "📖 *Portfólio FAC 2025*\n\nEstou processando o documento digital para envio. Em instantes você receberá nosso portfólio completo em PDF. ⏳")
                # Aqui futuramente enviaremos o PDF real
                user_states[remote_jid] = "MAIN_MENU"
            else:
                send_message(remote_jid, "Nossa inteligência está processando sua mensagem. Um de nossos consultores humanos será notificado para intervir e auxiliá-lo da melhor forma possível. 🧠")

        elif state == "AWAITING_OS":
            send_message(remote_jid, f"Recebi o número da OS: *{text}*. Estou consultando o sistema de manutenção... Um momento. 🔍\n\n(Simulação: A OS encontra-se em estágio de finalização técnica). Deseja falar com o técnico responsável?\n\nDigite *0* para voltar ao menu principal.")
            user_states[remote_jid] = "MAIN_MENU" if text == "0" else "AWAITING_OS"

        elif state == "AWAITING_COMMERCIAL":
            send_message(remote_jid, "Obrigado pelas informações. Registrei sua solicitação comercial. Nossa equipe entrará em contato em breve.\n\nDigite *0* para voltar ao menu principal.")
            user_states[remote_jid] = "MAIN_MENU" if text == "0" else "AWAITING_COMMERCIAL"

        # Adicionar outros estados conforme necessário

    return jsonify({"status": "success"}), 200

    return jsonify({"status": "success"}), 200

if __name__ == '__main__':
    port = int(os.getenv("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
