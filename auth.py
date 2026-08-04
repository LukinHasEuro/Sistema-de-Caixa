import secrets
from datetime import datetime, timedelta
from database import get_connection
import config


def gerar_tokens():
    """Gera um novo par de tokens (acesso + refresh), aleatórios e opacos."""
    return secrets.token_urlsafe(32), secrets.token_urlsafe(32)


def criar_sessao(ip_address, user_agent):
    """Cria uma sessão nova no banco e devolve os tokens + validade do acesso."""
    token_acesso, token_refresh = gerar_tokens()

    expira_em = datetime.now() + timedelta(minutes=config.ACCESS_TOKEN_MINUTOS)
    refresh_expira_em = datetime.now() + timedelta(days=config.REFRESH_TOKEN_DIAS)

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO sessoes (token_acesso, token_refresh, expira_em, refresh_expira_em, ip_address, user_agent)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (token_acesso, token_refresh, expira_em, refresh_expira_em, ip_address, user_agent))
    conn.commit()
    conn.close()

    return token_acesso, token_refresh, expira_em


def validar_token_acesso(token_acesso):
    """True se o access token existe no banco e ainda não expirou."""
    if not token_acesso:
        return False

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT expira_em FROM sessoes WHERE token_acesso = ?", (token_acesso,))
    resultado = cur.fetchone()
    conn.close()

    if not resultado:
        return False

    return datetime.now() <= datetime.fromisoformat(resultado[0])


def renovar_com_refresh(token_refresh, ip_address, user_agent):
    """Se o refresh token ainda é válido, gera um novo access token
    (mesma sessão, sem exigir senha de novo). Retorna (novo_token, expira_em)
    ou None se o refresh também já expirou/é inválido."""
    if not token_refresh:
        return None

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, refresh_expira_em FROM sessoes WHERE token_refresh = ?", (token_refresh,))
    resultado = cur.fetchone()

    if not resultado:
        conn.close()
        return None

    id_sessao, refresh_expira_em = resultado
    if datetime.now() > datetime.fromisoformat(refresh_expira_em):
        conn.close()
        return None

    novo_token_acesso = secrets.token_urlsafe(32)
    novo_expira_em = datetime.now() + timedelta(minutes=config.ACCESS_TOKEN_MINUTOS)

    cur.execute(
        "UPDATE sessoes SET token_acesso = ?, expira_em = ?, ip_address = ?, user_agent = ? WHERE id = ?",
        (novo_token_acesso, novo_expira_em, ip_address, user_agent, id_sessao)
    )
    conn.commit()
    conn.close()

    return novo_token_acesso, novo_expira_em


def deletar_sessao(token_acesso):
    """Logout: apaga a sessão do banco (invalida access e refresh juntos)."""
    if not token_acesso:
        return
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM sessoes WHERE token_acesso = ?", (token_acesso,))
    conn.commit()
    conn.close()


def limpar_sessoes_expiradas():
    """Remove do banco sessões cujo refresh também já expirou (faxina)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM sessoes WHERE refresh_expira_em < ?", (datetime.now(),))
    conn.commit()
    conn.close()
