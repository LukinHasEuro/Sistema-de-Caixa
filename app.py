from flask import Flask, render_template, redirect, url_for, render_template_string
from database import init_db
from routes.pagamento import pagamento_bp
from routes.telao import telao_bp
from routes.admin import admin_bp
import os
app = Flask(__name__)
init_db()

# importar rotas
# from routes.cliente import cliente_bp
from routes.pedido import pedido_bp
from routes.cozinha import cozinha_bp
from routes.export import export_bp

#app.register_blueprint(cliente_bp)
app.register_blueprint(pedido_bp)
app.register_blueprint(cozinha_bp)
app.register_blueprint(export_bp)
app.register_blueprint(pagamento_bp)
app.register_blueprint(telao_bp)
app.register_blueprint(admin_bp)
@app.route("/")
def index():
    return redirect("/pedido/")
@app.errorhandler(404)
def pagina_nao_encontrada(e):
    return render_template_string("""
    <div style="text-align:center; font-family:sans-serif; padding-top:100px; background:#1a1a1a; color:white; height:100vh;">
        <h1 style="font-size:80px; color:#ff4444; margin:0;">404</h1>
        <h2 style="color:#ffcc00;">Ops! Página não encontrada.</h2>
        <p>Parece que você se perdeu no cardápio.</p>
        <p>Você será redirecionado para o <strong>Início</strong> em <span id="contador">10</span> segundos...</p>
        <br>
        <a href="/pedido/" style="color:#ffcc00; text-decoration:none; border:1px solid #ffcc00; padding:10px 20px; border-radius:20px;">VOLTAR AGORA</a>

        <script>
            let tempo = 10;
            const display = document.getElementById('contador');
            
            setInterval(() => {
                tempo--;
                display.innerText = tempo;
                if (tempo <= 0) {
                    window.location.href = "/pedido/";
                }
            }, 1000);
        </script>
    </div>
    """), 404
    
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
