from flask import Flask, render_template, redirect, url_for, render_template_string, request, session, make_response
from database import init_db
from routes.pagamento import pagamento_bp
from routes.telao import telao_bp
from routes.admin import admin_bp
from routes.rede import rede_bp
from flask import request, abort
# from routes.nomes_proibidos import nome_valido
import os
import config
from auth import validar_token_acesso, renovar_com_refresh

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
init_db()

from routes.pedido import pedido_bp
from routes.cozinha import cozinha_bp
from routes.export import export_bp
from auth_routes import auth_bp

app.register_blueprint(pedido_bp)
app.register_blueprint(cozinha_bp)
app.register_blueprint(export_bp)
app.register_blueprint(pagamento_bp)
app.register_blueprint(telao_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(rede_bp)

# Prefixos que NÃO exigem login — tudo o mais no site passa pela checagem.
ROTAS_PUBLICAS = (
    "/auth/login",
    "/auth/logout",
    "/static/",
    "/telao",
)


@app.before_request
def exigir_login():
    if request.path.startswith(ROTAS_PUBLICAS):
        return  # rota pública, segue sem checar

    token_acesso = request.cookies.get("access_token")
    if validar_token_acesso(token_acesso):
        return  # sessão válida, segue o fluxo normal

    # Access token expirou (ou não existe): tenta renovar com o refresh,
    # sem pedir senha de novo — só se o refresh também expirou é que
    # vai pro login mesmo.
    token_refresh = request.cookies.get("refresh_token")
    novo = renovar_com_refresh(token_refresh, request.remote_addr, request.headers.get("User-Agent", ""))
    if novo:
        novo_token, _ = novo
        # o cookie novo só pode ser setado na RESPOSTA, então guarda
        # na sessão Flask e o after_request abaixo aplica no cookie.
        session["novo_access_token"] = novo_token
        return

    return redirect(f"/auth/login?next={request.path}")

@app.after_request
def aplicar_novo_access_token(response):
    if "novo_access_token" in session:
        response.set_cookie(
            "access_token", session.pop("novo_access_token"),
            max_age=config.ACCESS_TOKEN_MINUTOS * 60,
            httponly=True, secure=config.COOKIE_SECURE, samesite="Lax",
        )
    return response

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
    app.run(host=config.HOST, port=config.PORT, debug=True)