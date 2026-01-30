from flask import Blueprint, request, redirect
from database import get_connection

pedido_bp = Blueprint("pedido", __name__, url_prefix="/pedido")

@pedido_bp.route("/criar", methods=["POST"])
def criar():
    itens = request.form.getlist("item")
    if not itens:
        return redirect("/cliente?erro=pedido_vazio")
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO pedidos (status, total) VALUES ('em_preparo', 0)"
    )
    pedido_id = cur.lastrowid

    total = 0
    for i in itens:
        nome, preco = i.split("|")
        preco = float(preco)
        total += preco

        cur.execute(
            """
            INSERT INTO itens_pedido (pedido_id, nome, preco)
            VALUES (?, ?, ?)
            """,
            (pedido_id, nome, preco)
        )

    cur.execute(
        "UPDATE pedidos SET total = ? WHERE id = ?",
        (total, pedido_id)
    )

    conn.commit()
    conn.close()

    return redirect(f"/pagamento/pix/{pedido_id}")
