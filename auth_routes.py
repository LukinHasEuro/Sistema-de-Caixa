import time
import secrets
from flask import Blueprint, render_template, request, redirect, make_response, session
from auth import criar_sessao, deletar_sessao
import config

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

# Rate limiting simples em memória (reseta se o app reiniciar — aceitável
# pro cenário de evento único; não precisa de Redis pra isso).
_tentativas_login = {}


def _rate_limit_ok(ip_address):
    agora = time.time()
    tentativas = _tentativas_login.get(ip_address, [])
    tentativas = [t for t in tentativas if agora - t < config.LOGIN_JANELA_SEGUNDOS]
    _tentativas_login[ip_address] = tentativas
    return len(tentativas) < config.LOGIN_MAX_TENTATIVAS


def _registrar_tentativa_falha(ip_address):
    _tentativas_login.setdefault(ip_address, []).append(time.time())


def _next_seguro(destino):
    """Só aceita redirecionar para caminhos internos (evita open redirect
    tipo /auth/login?next=https://site-malicioso.com)."""
    if destino and destino.startswith("/") and not destino.startswith("//"):
        return destino
    return "/pedido/"


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    ip_address = request.remote_addr
    next_destino = _next_seguro(request.args.get("next") or request.form.get("next"))

    if not _rate_limit_ok(ip_address):
        return render_template(
            "login.html",
            erro=f"Muitas tentativas erradas. Aguarde {config.LOGIN_BLOQUEIO_SEGUNDOS}s e tente de novo.",
            csrf_token=session.get("csrf_token", secrets.token_hex(16)),
            next=next_destino,
        ), 429

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)

    if request.method == "GET":
        return render_template("login.html", csrf_token=session["csrf_token"], next=next_destino)

    # POST: valida CSRF + senha
    csrf_recebido = request.form.get("csrf_token", "")
    if not secrets.compare_digest(session.get("csrf_token", ""), csrf_recebido):
        session["csrf_token"] = secrets.token_hex(16)
        return render_template(
            "login.html",
            erro="Sessão do formulário expirou, tente novamente.",
            csrf_token=session["csrf_token"],
            next=next_destino,
        ), 400

    senha_fornecida = request.form.get("senha", "")
    if not secrets.compare_digest(senha_fornecida, config.ADMIN_SENHA):
        _registrar_tentativa_falha(ip_address)
        return render_template(
            "login.html",
            erro="Senha incorreta.",
            csrf_token=session["csrf_token"],
            next=next_destino,
        ), 401

    # Login correto: cria sessão + tokens, limpa tentativas desse IP
    _tentativas_login.pop(ip_address, None)
    user_agent = request.headers.get("User-Agent", "")
    token_acesso, token_refresh, _ = criar_sessao(ip_address, user_agent)

    resposta = make_response(redirect(next_destino))
    resposta.set_cookie(
        "access_token", token_acesso,
        max_age=config.ACCESS_TOKEN_MINUTOS * 60,
        httponly=True, secure=config.COOKIE_SECURE, samesite="Lax",
    )
    resposta.set_cookie(
        "refresh_token", token_refresh,
        max_age=config.REFRESH_TOKEN_DIAS * 86400,
        httponly=True, secure=config.COOKIE_SECURE, samesite="Lax",
    )
    return resposta


@auth_bp.route("/logout")
def logout():
    deletar_sessao(request.cookies.get("access_token"))
    resposta = make_response(redirect("/auth/login"))
    resposta.set_cookie("access_token", "", max_age=0)
    resposta.set_cookie("refresh_token", "", max_age=0)
    return resposta
