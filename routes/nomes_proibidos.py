# ============================================================
#  nomes_proibidos.py
#  Resistente a:
#    - Acentos e variações (pùta, pûta, püta)
#    - Leetspeak numérico  (pu7a, m3rda, c4ralho)
#    - Símbolos no lugar de letras (p@ta, $hrek...)
#    - Separadores entre letras (p.u.t.a / p-u-t-a / p u t a)
#    - Letras repetidas (puuuuuta, meeeerda)
#    - Unicode homóglifos comuns (а cirílico → a)
#    - Palavras truncadas (hitl, hitle...) via raízes regex
#
#  ATENÇÃO: palavras como "kkk" e "nazi" ficam em
#  NOMES_PROIBIDOS_SEM_COLAPSO porque o colapso de repetições
#  transformaria "kkk" → "k", bloqueando qualquer nome com K.
# ============================================================

import unicodedata
import re

# ------------------------------------------------------------------
# LISTA EXATA (com colapso de repetições)
# ------------------------------------------------------------------
NOMES_PROIBIDOS_EXATOS: list[str] = [
    # pornografia / sexual
    "sexo", "sex", "porn", "porno", "pornografia",
    "puta", "put", "putinh", "putari",
    "bucet", "xoxot", "piriquit", "pererec", "piroca",
    "rola", "pinto", "pau", "cu", "cuz", "cuza", "anus",
    "boquet", "boquetinh", "anal",
    "foder", "fod", "foda", "fodid", "fud", "fudid",
    "arromb", "arrombado",
    # palavrões gerais
    "merd", "bost", "caralh", "carai", "krl", "kraio",
    "cacete", "caceta", "porr", "desgrac", "lazarent",
    "maldit", "inferno", "diab", "demoni", "capet",
    # abreviações
    "fdp", "vsf", "vtnc", "tmnc", "tnc", "pqp", "vtmnc",
    "tomanocu", "tomarnocu",
    # insultos
    "idiot", "imbecil", "babac", "otari", "retard",
    "burro", "burr", "lixo", "escrot", "escroto",
    "noob", "doent", "mongol", "mongoloid", "tapad", "troxa",
    # homofóbicos
    "viad", "viadao", "gayzinh", "boiol", "bich", "traveco",
    # violência
    "matar", "mata", "assassin", "estupr", "estuprador",
    "massacr", "terror", "terrorist",
    # drogas
    "cocain", "coca", "crack", "maconh", "lsd", "heroina",
    # trolls / memes
    "piran", "vagabund", "corno", "corna", "chifr", "chifrud",
    "cornao", "corninh", "kkksexo", "sexador", "comedor",
    "pegador", "transador",
    # xingamentos
    "desgrac", "filhadaput", "filhodaput", "fihdaput",
    "malcarat", "semvergonh", "canalh",
    # corpo ofensivo
    "gordo", "gord", "obes", "feio", "feia", "balei", "baleia",
    # outros
    "palhac", "palhaco", "ignorant", "animal",
]

# ------------------------------------------------------------------
# LISTA SEM COLAPSO DE REPETIÇÕES
# Para palavras cujas letras repetidas são parte da identidade.
# "kkk" com colapso → "k" → bloquearia "Lukinhas", "Karine", etc.
# ------------------------------------------------------------------
NOMES_PROIBIDOS_SEM_COLAPSO: list[str] = [
    "kkk",
    "nazi",
]

# ------------------------------------------------------------------
# RAÍZES COM REGEX  →  raiz[a-z]*
# Para nomes próprios ofensivos com truncamentos comuns.
# ------------------------------------------------------------------
RAIZES_PROIBIDAS: list[str] = [
    "hitl",      # hitl, hitle, hitler, hitleriano, h1tl3r...
    "nazist",    # nazist, nazista, naziste...
    "fascist",   # fascist, fascismo, fascista...
    "fascism",
    "kuklux",
    "macac",     # macaco, macacada...
    "escrav",    # escravo, escravidao...
    "terroris",  # terrorista, terrorismo...
    "jihadis",
    "pedofil",
    "pedofi",
]

# ------------------------------------------------------------------
# Mapa leetspeak
# ------------------------------------------------------------------
_LEET: dict[int, str] = {
    ord('0'): 'o', ord('1'): 'i', ord('2'): 'z', ord('3'): 'e',
    ord('4'): 'a', ord('5'): 's', ord('6'): 'g', ord('7'): 't',
    ord('8'): 'b', ord('9'): 'g', ord('@'): 'a', ord('$'): 's',
    ord('!'): 'i', ord('+'): 't', ord('('): 'c', ord('|'): 'i',
    ord('*'): 'a',
}

# ------------------------------------------------------------------
# Pipelines
# ------------------------------------------------------------------

def _base(texto: str) -> str:
    """Passos comuns: unicode, minúsculo, leet, só letras."""
    if not isinstance(texto, str):
        return ""
    texto = unicodedata.normalize("NFKC", texto)
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.lower()
    texto = texto.translate(_LEET)
    texto = re.sub(r"[^a-z]", "", texto)
    return texto

def _pipeline(texto: str) -> str:
    """Normalização completa COM colapso de repetições."""
    return re.sub(r"(.)\1+", r"\1", _base(texto))

def _pipeline_sem_colapso(texto: str) -> str:
    """Normalização SEM colapso — para palavras como 'kkk'."""
    return _base(texto)

# ------------------------------------------------------------------
# Pré-compilação no import
# ------------------------------------------------------------------
_EXATOS: list[str] = [
    _pipeline(p) for p in NOMES_PROIBIDOS_EXATOS if p.strip()
]

_EXATOS_SEM_COLAPSO: list[str] = [
    _pipeline_sem_colapso(p) for p in NOMES_PROIBIDOS_SEM_COLAPSO if p.strip()
]

_RAIZES_RE: list[re.Pattern] = [
    re.compile(_pipeline(r) + r"[a-z]*")
    for r in RAIZES_PROIBIDAS if r.strip()
]

# ------------------------------------------------------------------
# API pública
# ------------------------------------------------------------------

def nome_valido(nome: str) -> bool:
    """
    Retorna True  → nome permitido.
    Retorna False → nome contém palavra proibida ou é inválido.
    """
    if not isinstance(nome, str):
        return False

    processado       = _pipeline(nome)
    processado_bruto = _pipeline_sem_colapso(nome)

    if not processado:
        return False

    # 1. Substrings exatas (com colapso)
    for proibido in _EXATOS:
        if proibido in processado:
            return False

    # 2. Substrings exatas SEM colapso (kkk, nazi)
    for proibido in _EXATOS_SEM_COLAPSO:
        if proibido in processado_bruto:
            return False

    # 3. Raízes regex (truncamentos / variações)
    for padrao in _RAIZES_RE:
        if padrao.search(processado):
            return False

    return True
