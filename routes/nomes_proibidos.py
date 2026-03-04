# ============================================================
#  nomes_proibidos.py
#  Adicione aqui os nomes/palavras que não devem aparecer
#  no telão. A verificação é case-insensitive e ignora acentos.
# ============================================================

import unicodedata
import re

NOMES_PROIBIDOS = [
    # Palavrões 
    "puta",
    "merda",
    "bosta",
    "caralho",
    "porra",
    "viado",
    "buceta",
    "cuzao",
    "cu",
    "fdp",
    "filhadaputa",
    "desgraça",
    "inferno",
    # "gerente",
    # "caixa",
]

def _normalizar(texto: str) -> str:
    """Remove acentos e coloca em minúsculo para comparação."""
    nfkd = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in nfkd if not unicodedata.combining(c))
    return sem_acento.lower().strip()

def nome_valido(nome: str) -> bool:
    """
    Retorna True se o nome é permitido, False se contiver
    alguma palavra da lista de proibidos.
    """
    nome_norm = _normalizar(nome)
    # Remove caracteres não-alfabéticos para pegar variações como "put@"
    nome_limpo = re.sub(r"[^a-z]", "", nome_norm)

    for proibido in NOMES_PROIBIDOS:
        proibido_norm = _normalizar(proibido)
        proibido_limpo = re.sub(r"[^a-z]", "", proibido_norm)
        if proibido_limpo in nome_limpo:
            return False
    return True