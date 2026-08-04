import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DATABASE_PATH = os.path.join(BASE_DIR, "instance", "database.db")

HOST = "0.0.0.0"
PORT = 5000

# ── Autenticação (login preventivo) ────────────────────────────
# A senha e a chave de sessão podem ser definidas por variável de
# ambiente (ex: `set BIGBIG_ADMIN_SENHA=...` antes de rodar o .exe),
# sem precisar editar este arquivo nem recompilar. Se a variável não
# existir, usa o valor padrão abaixo
ADMIN_SENHA = os.environ.get("BIGBIG_ADMIN_SENHA", "SenhaTempEssa")
SECRET_KEY = os.environ.get("BIGBIG_SECRET_KEY", "Th1gasNKai0Equalt0BlackHoles")

# Tempo de vida dos tokens de sessão
ACCESS_TOKEN_MINUTOS = 180
REFRESH_TOKEN_DIAS = 3

# Cookies "Secure" só funcionam em HTTPS. Como a rede do evento é
# WiFi local sem certificado, isso fica False.
COOKIE_SECURE = False

# Tentativas de senha erradas permitidas antes de bloquear um IP
LOGIN_MAX_TENTATIVAS = 5
LOGIN_JANELA_SEGUNDOS = 300  # 5 minutos
LOGIN_BLOQUEIO_SEGUNDOS = 60