from flask import Blueprint, render_template, request, redirect
from database import get_connection
import json

pedido_bp = Blueprint("pedido", __name__, url_prefix="/pedido")

@pedido_bp.route("/")
def landing():
    return render_template("index_landing.html")

@pedido_bp.route("/fazer")
def fazer_pedido():
    with open("itens.json", "r", encoding="utf-8") as f:
        itens = json.load(f)
    return render_template("index_pedido.html", itens=itens)

@pedido_bp.route("/criar", methods=["POST"])
def criar():
    itens = request.form.getlist("item")
    metodo = request.form.get("metodo_pagamento") # Captura o método escolhido
    
    if not itens:
        return redirect("/pedido/fazer?erro=pedido_vazio")
        
    conn = get_connection()
    cur = conn.cursor()
    
    # Criamos o pedido
    cur.execute("INSERT INTO pedidos (status, total, codigo) VALUES ('pendente_pagamento', 0, '---')")
    pedido_id = cur.lastrowid

    total = 0
    for i in itens:
        nome, preco = i.split("|")
        total += float(preco)
        cur.execute("INSERT INTO itens_pedido (pedido_id, nome, preco) VALUES (?, ?, ?)", (pedido_id, nome, float(preco)))

    cur.execute("UPDATE pedidos SET total = ? WHERE id = ?", (total, pedido_id))
    conn.commit()
    conn.close()

    if metodo == "pix":
        return redirect(f"/pagamento/pix/{pedido_id}")
    else:
        return redirect(f"/pagamento/dinheiro/{pedido_id}")