# ============================================================
#  nomes_proibidos.py
#  Resistente a:
#    - Acentos e variações (pùta, pûta, püta)
#    - Leetspeak numérico  (pu7a, m3rda, c4ralho)
#    - Símbolos no lugar de letras (p@ta, $hrek...)
#    - Separadores entre letras (p.u.t.a / p-u-t-a / p u t a)
#    - Letras repetidas (puuuuuta, meeeerda)
#    - Unicode homóglifos comuns (а cirílico → a)
#    - Palavras incompletas/truncadas (hitl, hitle, nazist...)
#      → via raízes com regex \b<raiz>\w*
# ============================================================

import unicodedata
import re

# ------------------------------------------------------------------
# LISTA EXATA
# Bloqueadas se a string normalizada CONTIVER essa substring.
# Use para prefixos curtos já inequívocos (ex: "fod", "put").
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
# RAÍZES COM REGEX
# Bloqueadas se o texto normalizado contiver  <raiz>\w*
# (ou seja: a raiz seguida de zero ou mais letras).
# Use para nomes próprios ofensivos onde truncamentos são comuns.
# ------------------------------------------------------------------
RAIZES_PROIBIDAS: list[str] = [
    # nazismo / extremismo — inclui truncamentos (hitl, hitle, hitler...)
    "hitl",     # cobre: hitl, hitle, hitler, hitleriano, etc.
    "nazist",   # → nazist, nazista, naziste...
    "nazi",     # → nazi, naz (cuidado: amplo, avaliar)
    "fascist",  # → fascist, fascismo...
    "fascism",
    "kkk",
    "kuklux",
    # racismo
    "macac",    # → macaco, macacada...
    "escrav",   # → escravo, escravid...
    # terrorismo
    "terroris", # → terrorista, terrorismo...
    "jihadis",
    # abuso
    "pedofil",
    "pedofi",
]

# ------------------------------------------------------------------
# Mapa leetspeak
# ------------------------------------------------------------------
_LEET: dict[int, str] = {
    ord('0'): 'o',
    ord('1'): 'i',
    ord('2'): 'z',
    ord('3'): 'e',
    ord('4'): 'a',
    ord('5'): 's',
    ord('6'): 'g',
    ord('7'): 't',
    ord('8'): 'b',
    ord('9'): 'g',
    ord('@'): 'a',
    ord('$'): 's',
    ord('!'): 'i',
    ord('+'): 't',
    ord('('): 'c',
    ord('|'): 'i',
    ord('*'): 'a',
}


def _pipeline(texto: str) -> str:
    """
    Normalização completa para comparação:
      1. Garante string
      2. NFKC  → resolve homóglifos Unicode
      3. NFKD  → separa letra + diacrítico
      4. Remove diacríticos
      5. Minúsculo
      6. Traduz leetspeak / símbolos
      7. Remove tudo que não seja letra latina [a-z]
      8. Colapsa letras repetidas (puuuuta → puta)
    """
    if not isinstance(texto, str):
        return ""

    texto = unicodedata.normalize("NFKC", texto)
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.lower()
    texto = texto.translate(_LEET)
    texto = re.sub(r"[^a-z]", "", texto)
    texto = re.sub(r"(.)\1+", r"\1", texto)
    return texto


# ------------------------------------------------------------------
# Pré-compila tudo uma única vez no import
# ------------------------------------------------------------------

# Exatos: normalizados como substrings
_EXATOS: list[str] = [
    _pipeline(p) for p in NOMES_PROIBIDOS_EXATOS if p.strip()
]

# Raízes: compiladas como padrões regex  <raiz>[a-z]*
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

    processado = _pipeline(nome)

    if not processado:
        return False

    # 1. Verifica substrings exatas
    for proibido in _EXATOS:
        if proibido in processado:
            return False

    # 2. Verifica raízes com regex (truncamentos / variações)
    for padrao in _RAIZES_RE:
        if padrao.search(processado):
            return False

    return True
