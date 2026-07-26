from flask import Blueprint, render_template, request, redirect
from database import get_connection
from routes.nomes_proibidos import nome_valido
from urllib.parse import quote
import json
import sqlite3

pedido_bp = Blueprint("pedido", __name__, url_prefix="/pedido")

ITENS_JSON_PATH = "itens.json"


def carregar_itens():
    with open(ITENS_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def salvar_itens(itens):
    with open(ITENS_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=4)


def baixar_estoque(itens, nome, qtd):
    """Decrementa o counter do item pelo nome. Counter -1 = ilimitado, nunca mexe."""
    for item in itens:
        if item.get("nome") == nome:
            counter = item.get("counter", -1)
            if counter == -1:
                continue
            item["counter"] = max(0, counter - qtd)
            break


def verificar_estoque(itens, quantidades_pedidas):
    """Confere se há counter suficiente para cada item pedido.
    Retorna o nome do primeiro item sem estoque suficiente, ou None se tudo ok."""
    estoque_por_nome = {item.get("nome"): item.get("counter", -1) for item in itens}
    for nome, qtd_pedida in quantidades_pedidas.items():
        counter = estoque_por_nome.get(nome, -1)
        if counter != -1 and qtd_pedida > counter:
            return nome
    return None


@pedido_bp.route("/")
def landing():
    return render_template("index_landing.html")

@pedido_bp.route("/fazer")
def fazer_pedido():
    itens = carregar_itens()
    erro = request.args.get("erro", "")
    item_erro = request.args.get("item", "")
    return render_template("index_pedido.html", itens=itens, erro=erro, item_erro=item_erro)

@pedido_bp.route("/criar", methods=["POST"])
def criar():
    itens_recebidos = request.form.getlist("item")
    metodo = request.form.get("metodo_pagamento")
    nome_cliente = request.form.get("nome_cliente", "").strip()[:20]
    idempotency_key = request.form.get("idempotency_key", "").strip()

    if not itens_recebidos:
        return redirect("/pedido/fazer?erro=pedido_vazio")

    # Valida nome
    if not nome_cliente:
        return redirect("/pedido/fazer?erro=nome_vazio")

    if not nome_valido(nome_cliente):
        return redirect("/pedido/fazer?erro=nome_proibido")

    conn = get_connection()
    cur = conn.cursor()

    # Reenvio do mesmo pedido (ex: queda de rede no meio do processamento
    # anterior) — se já existe um pedido com essa chave, não processa de
    # novo: só manda o cliente pra tela de pagamento do pedido já criado.
    if idempotency_key:
        cur.execute(
            "SELECT id, metodo_pagamento FROM pedidos WHERE idempotency_key = ?",
            (idempotency_key,)
        )
        existente = cur.fetchone()
        if existente:
            conn.close()
            return redirect(f"/pagamento/{existente[1]}/{existente[0]}")

    # Parse os itens do carrinho ANTES de mexer no banco
    itens_parseados = []
    for i in itens_recebidos:
        partes = i.split("|")
        if len(partes) < 2:
            continue

        nome = partes[0]
        preco_unit = float(partes[1])
        obs = partes[2] if len(partes) > 2 else ""
        qtd = int(partes[3]) if len(partes) > 3 and partes[3] != "" else 1

        itens_parseados.append((nome, preco_unit, obs, qtd))

    quantidades_pedidas = {}
    for nome, _, _, qtd in itens_parseados:
        quantidades_pedidas[nome] = quantidades_pedidas.get(nome, 0) + qtd

    itens_cardapio = carregar_itens()

    item_sem_estoque = verificar_estoque(itens_cardapio, quantidades_pedidas)
    if item_sem_estoque:
        conn.close()
        return redirect(f"/pedido/fazer?erro=estoque_insuficiente&item={quote(item_sem_estoque)}")

    try:
        cur.execute(
            "INSERT INTO pedidos (status, total, codigo, metodo_pagamento, nome_cliente, idempotency_key) VALUES ('pendente_pagamento', 0, '---', ?, ?, ?)",
            (metodo, nome_cliente, idempotency_key or None)
        )
    except sqlite3.IntegrityError:
        # Corrida rara: duas requisições com a mesma chave chegaram quase
        # juntas e a outra já inseriu entre nosso SELECT e este INSERT.
        cur.execute(
            "SELECT id, metodo_pagamento FROM pedidos WHERE idempotency_key = ?",
            (idempotency_key,)
        )
        existente = cur.fetchone()
        conn.close()
        return redirect(f"/pagamento/{existente[1]}/{existente[0]}")

    pedido_id = cur.lastrowid

    total_pedido = 0
    for nome, preco_unit, obs, qtd in itens_parseados:
        total_pedido += preco_unit * qtd

        cur.execute("""
            INSERT INTO itens_pedido (pedido_id, nome, preco, quantidade, observacao)
            VALUES (?, ?, ?, ?, ?)
        """, (pedido_id, nome, preco_unit, qtd, obs))

        baixar_estoque(itens_cardapio, nome, qtd)

    cur.execute("UPDATE pedidos SET total = ? WHERE id = ?", (total_pedido, pedido_id))
    conn.commit()
    conn.close()

    salvar_itens(itens_cardapio)

    return redirect(f"/pagamento/{metodo}/{pedido_id}")