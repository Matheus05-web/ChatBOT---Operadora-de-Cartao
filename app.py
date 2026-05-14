import sys
import os
import json
import csv
import re
import unicodedata

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'crud')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Banco de dados')))

from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

BANCO      = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Banco de dados', 'operadora_cartao.db'))
PERGUNTAS  = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Banco de dados', 'perguntas.csv'))
RESPOSTAS  = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Banco de dados', 'respostas.json'))


def normalizar(texto):
    texto = texto.lower().strip()
    return ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )

def carregar_respostas():
    with open(RESPOSTAS, encoding='utf-8') as f:
        return json.load(f)

MAPA_CATEGORIAS = {
    "limite":       ["limite"],
    "fatura":       ["fatura"],
    "contestação":  ["contestacao", "contestar", "nao reconheco", "compra indevida", "nao autorizei",
                     "clonado", "fraude", "estorno", "cobranca indevida", "compra duplicada",
                     "transacao desconhecida", "valor errado na compra"],
    "cartão":       ["cartao", "segunda via", "reemitir", "chip", "virtual", "internacional nao funciona"],
    "juros":        ["juros", "taxa", "tarifa", "encargo", "iof", "multa", "refinanciamento",
                     "taxas abusivas", "juros compostos"],
    "saldo":        ["saldo", "extrato", "transacoes", "gastos", "historico", "compras recentes",
                     "ultimas transacoes", "quanto ja gastei"],
    "conta":        ["senha", "login", "acesso", "dados", "email", "telefone", "endereco",
                     "cpf", "conta", "cadastro", "usuario", "autenticacao"],
    "atendimento":  ["atendente", "suporte", "reclamacao", "chamado", "protocolo", "feedback",
                     "ajuda", "nao resolveu", "atendimento"],
    "benefícios":   ["beneficio", "pontos", "cashback", "promocao", "milhas", "resgatar",
                     "vantagens", "clube", "campanha", "bonus"],
    "bloqueio":     ["bloquear", "bloqueio", "bloquei", "travar", "impedir uso"],
    "desbloqueio":  ["desbloquear", "desbloqueio", "liberar", "reativar cartao"],
    "parcelamento": ["parcelar", "parcelamento", "parcelas", "dividir fatura"],
    "vencimento":   ["vencimento", "vence", "quando pagar", "data de pagamento", "data limite"],
    "cancelamento": ["cancelar", "cancelamento", "encerrar"],
    "senha":        ["senha", "redefinir senha", "recuperar senha", "trocar senha"],
}


def identificar_categoria(mensagem):
    msg = normalizar(mensagem)
    for categoria, palavras in MAPA_CATEGORIAS.items():
        for palavra in palavras:
            if normalizar(palavra) in msg:
                return categoria
    return None


def conectar():
    return sqlite3.connect(BANCO)

def buscar_cliente_por_cpf(cpf):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM clientes WHERE cpf = ?", (cpf,))
    cliente = cursor.fetchone()
    conexao.close()
    return cliente

def buscar_cliente_por_id(id_cliente):
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM clientes WHERE id = ?", (id_cliente,))
    cliente = cursor.fetchone()
    conexao.close()
    return cliente

def cliente_para_dict(cliente):
    if not cliente:
        return None
    return {
        "id": cliente[0],
        "nome": cliente[1],
        "cpf": cliente[2],
        "numero_cartao": cliente[3],
        "limite_total": cliente[4],
        "limite_disponivel": cliente[5],
        "fatura_atual": cliente[6],
        "vencimento_cartao": cliente[7],
        "status_cartao": cliente[8],
    }


def processar_mensagem(mensagem, contexto):
    msg      = mensagem.lower().strip()
    etapa    = contexto.get("etapa", "inicio")
    cliente  = contexto.get("cliente", None)
    respostas = carregar_respostas()

    if etapa == "inicio":
        contexto["etapa"] = "aguardando_cpf"
        return (
            "Olá! Seja bem-vindo à <strong>Central de Atendimento</strong>.<br><br>"
            "Para continuar, informe seu <strong>CPF</strong> (somente números).",
            contexto
        )

    if etapa == "aguardando_cpf":
        cpf_limpo = re.sub(r'\D', '', mensagem)
        if len(cpf_limpo) == 11:
            cliente_db = (
                buscar_cliente_por_cpf(cpf_limpo) or
                buscar_cliente_por_cpf(f"{cpf_limpo[:3]}.{cpf_limpo[3:6]}.{cpf_limpo[6:9]}-{cpf_limpo[9:]}")
            )
            if cliente_db:
                c = cliente_para_dict(cliente_db)
                contexto["cliente"] = c
                contexto["etapa"] = "autenticado"
                return (
                    f"Olá, <strong>{c['nome']}</strong>! Identidade confirmada.<br><br>"
                    "Como posso te ajudar hoje? Você pode me perguntar sobre:<br><br>"
                    " <strong>Limite</strong> ·  <strong>Fatura</strong> · <strong>Cartão</strong><br>"
                    " <strong>Bloqueio/Desbloqueio</strong> ·  <strong>Parcelamento</strong><br>"
                    " <strong>Vencimento</strong> ·  <strong>Benefícios</strong> · e muito mais!<br><br>"
                    "Ou escolha uma opção rápida:<br>"
                    "1️⃣ Saldo e limite &nbsp; "
                    "2️⃣ Fatura atual &nbsp; "
                    "3️⃣ Status do cartão<br>"
                    "4️⃣ Dados do cartão &nbsp; "
                    "0️⃣ Encerrar",
                    contexto
                )
            else:
                return (
                    "CPF não encontrado. Verifique e tente novamente.",
                    contexto
                )
        else:
            return ("CPF inválido. Informe os <strong>11 dígitos</strong> do CPF.", contexto)


    if etapa == "autenticado" and cliente:
        c = cliente

        if msg in ["0", "sair", "encerrar", "tchau", "bye", "obrigado", "obrigada"]:
            contexto = {"etapa": "inicio"}
            return (
                f"Atendimento encerrado. Obrigado, <strong>{c['nome']}</strong>! Até logo ",
                contexto
            )

        if msg == "1":
            return (
                f" <strong>Saldo e Limite</strong><br><br>"
                f"Limite total: <strong>R$ {c['limite_total']:,.2f}</strong><br>"
                f"Limite disponível: <strong>R$ {c['limite_disponivel']:,.2f}</strong><br>"
                f"Limite utilizado: <strong>R$ {c['limite_total'] - c['limite_disponivel']:,.2f}</strong>",
                contexto
            )

        if msg == "2":
            return (
                f" <strong>Fatura Atual</strong><br><br>"
                f"Valor: <strong>R$ {c['fatura_atual']:,.2f}</strong><br>"
                f"Vencimento: <strong>{c['vencimento_cartao']}</strong>",
                contexto
            )

        if msg == "3":
            emoji = "✅" if c['status_cartao'] == "ativo" else "🔒"
            return (
                f" <strong>Status do Cartão</strong><br><br>"
                f"{emoji} Seu cartão está: <strong>{c['status_cartao'].upper()}</strong>",
                contexto
            )

        if msg == "4":
            numero = c['numero_cartao']
            mascarado = "**** **** **** " + numero[-4:] if len(numero) >= 4 else numero
            return (
                f"<strong>Dados do Cartão</strong><br><br>"
                f"Titular: <strong>{c['nome']}</strong><br>"
                f"Número: <strong>{mascarado}</strong><br>"
                f"Vencimento: <strong>{c['vencimento_cartao']}</strong><br>"
                f"Status: <strong>{c['status_cartao']}</strong>",
                contexto
            )

       
        categoria = identificar_categoria(mensagem)
        if categoria and categoria in respostas:
            return (f" {respostas[categoria]}", contexto)

        return (
            "Não entendi bem sua dúvida. Tente perguntar de outra forma, ou escolha:<br><br>"
            "1️⃣ Saldo e limite &nbsp; "
            "2️⃣ Fatura atual &nbsp; "
            "3️⃣ Status do cartão<br>"
            "4️⃣ Dados do cartão &nbsp;"
            "0️⃣ Encerrar",
            contexto
        )

    contexto["etapa"] = "inicio"
    return ("Para começar, informe seu <strong>CPF</strong>.", contexto)


@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    dados    = request.get_json()
    mensagem = dados.get("mensagem", "")
    contexto = dados.get("contexto", {"etapa": "inicio"})
    resposta, novo_contexto = processar_mensagem(mensagem, contexto)
    return jsonify({"resposta": resposta, "contexto": novo_contexto})

@app.route("/clientes")
def listar_clientes():
    conexao  = conectar()
    cursor   = conexao.cursor()
    cursor.execute("SELECT * FROM clientes")
    clientes = [cliente_para_dict(c) for c in cursor.fetchall()]
    conexao.close()
    return render_template("clientes.html", clientes=clientes)

if __name__ == "__main__":
    app.run(debug=True)