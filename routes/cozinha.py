from flask import Blueprint, render_template, redirect
from database import get_connection
from datetime import datetime

cozinha_bp = Blueprint("cozinha", __name__, url_prefix="/cozinha")

@cozinha_bp.route("/")
def cozinha():
    conn = get_connection()
    # 1. Buscamos todos os pedidos em preparo
    pedidos_rows = conn.execute(
        """
        SELECT id, codigo, total
        FROM pedidos
        WHERE status = 'em_preparo'
        ORDER BY id
        """
    ).fetchall()
    
    pedidos_com_itens = []
    
    # 2. Para cada pedido, buscamos os itens e suas observações
    for pedido in pedidos_rows:
        itens = conn.execute(
            """
            SELECT nome, observacao 
            FROM itens_pedido 
            WHERE pedido_id = ?
            """, (pedido['id'],)
        ).fetchall()
        
        # Criamos um dicionário combinando os dados do pedido com seus itens
        pedidos_com_itens.append({
            'id': pedido['id'],
            'codigo': pedido['codigo'],
            'total': pedido['total'],
            'itens': itens
        })
        
    conn.close()
    return render_template("cozinha/index.html", pedidos=pedidos_com_itens)

@cozinha_bp.route("/pronto/<int:pedido_id>")
def marcar_pronto(pedido_id):
    agora_br = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    conn = get_connection()
    conn.execute(
        """
        UPDATE pedidos
        SET status = 'pronto',
            pronto_em = ?
        WHERE id = ?
        """,
        (agora_br, pedido_id)
    )
    conn.commit()
    conn.close()
    return redirect("/cozinha")

@cozinha_bp.route("/entregar/<int:pedido_id>", methods=["POST"])
def entregar(pedido_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE pedidos SET status = 'entregue' WHERE id = ?",
        (pedido_id,)
    )
    conn.commit()
    conn.close()
    return redirect("/cozinha")