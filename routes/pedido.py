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
    # O frontend deve enviar os itens num formato que possa separar, 
    # por exemplo: "X-Salada|12.0|Sem Cebola, Sem Tomate"
    itens_recebidos = request.form.getlist("item")
    metodo = request.form.get("metodo_pagamento")
    
    if not itens_recebidos:
        return redirect("/pedido/fazer?erro=pedido_vazio")
        
    conn = get_connection()
    cur = conn.cursor()
    
    # 1. Cria o registo do pedido
    cur.execute("INSERT INTO pedidos (status, total, codigo) VALUES ('pendente_pagamento', 0, '---')")
    pedido_id = cur.lastrowid

    total = 0
    # 2. Processa cada item selecionado
    for i in itens_recebidos:
        partes = i.split("|")
        nome = partes[0]
        preco = float(partes[1])
        # Se houver observação (removidos), captura; se não, fica vazio
        obs = partes[2] if len(partes) > 2 else ""
        
        total += preco
        
        # 3. Salva na tabela itens_pedido com a coluna observacao que criamos no database.py
        cur.execute(
            "INSERT INTO itens_pedido (pedido_id, nome, preco, observacao) VALUES (?, ?, ?, ?)", 
            (pedido_id, nome, preco, obs)
        )

    cur.execute("UPDATE pedidos SET total = ? WHERE id = ?", (total, pedido_id))
    conn.commit()
    conn.close()

    if metodo == "pix":
        return redirect(f"/pagamento/pix/{pedido_id}")
    else:
        return redirect(f"/pagamento/dinheiro/{pedido_id}")