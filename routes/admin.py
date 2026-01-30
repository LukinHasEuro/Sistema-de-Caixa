import json
import os
from flask import Blueprint, render_template, request, redirect
from database import get_connection

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")
JSON_FILE = "itens.json"

@admin_bp.route("/")
def index():
    conn = get_connection()
    query = """
        SELECT SUM(total) FROM pedidos 
        WHERE status IN ('em_preparo', 'pronto', 'entregue')
    """
    resultado = conn.execute(query).fetchone()
    total_vendas = resultado[0] if resultado[0] else 0
    
    total_pedidos = conn.execute("SELECT COUNT(*) FROM pedidos WHERE status != 'pendente_pagamento'").fetchone()[0]
    
    conn.close()
    return render_template("admin/index.html", total_vendas=total_vendas, total_pedidos=total_pedidos)

@admin_bp.route("/itens")
def editar_itens():
    if os.path.exists(JSON_FILE):
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            conteudo = f.read()
    else:
        conteudo = "[]"
    return render_template("admin/editar_itens.html", conteudo=conteudo)

@admin_bp.route("/itens/salvar", methods=["POST"])
def salvar_itens():
    novo_conteudo = request.form.get("conteudo")
    try:
        json_validado = json.loads(novo_conteudo)
        with open(JSON_FILE, "w", encoding="utf-8") as f:
            json.dump(json_validado, f, indent=4, ensure_ascii=False)
        return redirect("/admin/itens?sucesso=1")
    except json.JSONDecodeError:
        return "Erro: JSON Inválido!", 400