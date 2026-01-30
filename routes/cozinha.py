from flask import Blueprint, render_template, redirect
from database import get_connection
from datetime import datetime

cozinha_bp = Blueprint("cozinha", __name__, url_prefix="/cozinha")

@cozinha_bp.route("/")
def cozinha():
    conn = get_connection()
    pedidos = conn.execute(
        """
        SELECT id, codigo, total
        FROM pedidos
        WHERE status = 'em_preparo'
        ORDER BY id
        """
    ).fetchall()
    conn.close()
    return render_template("cozinha/index.html", pedidos=pedidos)




@cozinha_bp.route("/pronto/<int:pedido_id>")
def marcar_pronto(pedido_id)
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
