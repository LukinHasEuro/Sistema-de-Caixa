from flask import Blueprint, render_template, request, redirect
from database import get_connection
from routes.nomes_proibidos import nome_valido
import json

pedido_bp = Blueprint("pedido", __name__, url_prefix="/pedido")

@pedido_bp.route("/")
def landing():
    return render_template("index_landing.html")

@pedido_bp.route("/fazer")
def fazer_pedido():
    with open("itens.json", "r", encoding="utf-8") as f:
        itens = json.load(f)
    erro = request.args.get("erro", "")
    return render_template("index_pedido.html", itens=itens, erro=erro)

@pedido_bp.route("/criar", methods=["POST"])
def criar():
    itens_recebidos = request.form.getlist("item")
    metodo = request.form.get("metodo_pagamento")
    nome_cliente = request.form.get("nome_cliente", "").strip()[:20]

    if not itens_recebidos:
        return redirect("/pedido/fazer?erro=pedido_vazio")

    # Valida nome
    if not nome_cliente:
        return redirect("/pedido/fazer?erro=nome_vazio")

    if not nome_valido(nome_cliente):
        return redirect("/pedido/fazer?erro=nome_proibido")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO pedidos (status, total, codigo, metodo_pagamento, nome_cliente) VALUES ('pendente_pagamento', 0, '---', ?, ?)",
        (metodo, nome_cliente)
    )
    pedido_id = cur.lastrowid

    total_pedido = 0
    for i in itens_recebidos:
        partes = i.split("|")
        if len(partes) < 2:
            continue

        nome = partes[0]
        preco_unit = float(partes[1])
        obs = partes[2] if len(partes) > 2 else ""
        qtd = int(partes[3]) if len(partes) > 3 and partes[3] != "" else 1

        total_pedido += preco_unit * qtd

        cur.execute("""
            INSERT INTO itens_pedido (pedido_id, nome, preco, quantidade, observacao)
            VALUES (?, ?, ?, ?, ?)
        """, (pedido_id, nome, preco_unit, qtd, obs))

    cur.execute("UPDATE pedidos SET total = ? WHERE id = ?", (total_pedido, pedido_id))
    conn.commit()
    conn.close()

    return redirect(f"/pagamento/{metodo}/{pedido_id}")