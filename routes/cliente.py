from flask import Blueprint, render_template
import json

cliente_bp = Blueprint("cliente", __name__)

@cliente_bp.route("/cliente")
def cliente():
    with open("itens.json") as f:
        itens = json.load(f)
    return render_template("cliente/index.html", itens=itens)
