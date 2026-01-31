from flask import Flask, render_template, redirect, url_for
from database import init_db
from routes.pagamento import pagamento_bp
from routes.telao import telao_bp
from routes.admin import admin_bp
import os
app = Flask(__name__)
init_db()

# Importar rotas
from routes.cliente import cliente_bp
from routes.pedido import pedido_bp
from routes.cozinha import cozinha_bp
from routes.export import export_bp

app.register_blueprint(cliente_bp)
app.register_blueprint(pedido_bp)
app.register_blueprint(cozinha_bp)
app.register_blueprint(export_bp)
app.register_blueprint(pagamento_bp)
app.register_blueprint(telao_bp)
app.register_blueprint(admin_bp)
@app.route("/")
def index():
    return redirect("/pedido/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
