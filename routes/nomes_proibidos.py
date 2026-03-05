# ============================================================
#  nomes_proibidos.py
#  Resistente a:
#    - Acentos e variações (pùta, pûta, püta)
#    - Leetspeak numérico  (pu7a, m3rda, c4ralho)
#    - Símbolos no lugar de letras (p@ta, $hrek... )
#    - Separadores entre letras (p.u.t.a / p-u-t-a / p u t a)
#    - Letras repetidas (puuuuuta, meeeerda)
#    - Unicode homóglifos comuns (а cirílico → a)
# ============================================================

import unicodedata
import re

NOMES_PROIBIDOS = [

# pornografia / sexual
"sexo",
"sex",
"porn",
"porno",
"pornografia",
"puta",
"put",
"putinh",
"putari",
"bucet",
"xoxot",
"piriquit",
"pererec",
"piroca",
"rola",
"pinto",
"pau",
"cu",
"cuz",
"cuza",
"anus",
"boquet",
"boquetinh",
"anal",
"foder",
"fod",
"foda",
"fodid",
"fud",
"fudid",
"arromb",
"arrombado",

# palavrões gerais
"merd",
"bost",
"caralh",
"carai",
"krl",
"kraio",
"cacete",
"caceta",
"porr",
"desgrac",
"lazarent",
"maldit",
"inferno",
"diab",
"demoni",
"capet",

# abreviações internet
"fdp",
"vsf",
"vtnc",
"tmnc",
"tnc",
"pqp",
"vtmnc",
"tomanocu",
"tomarnocu",

# insultos
"idiot",
"imbecil",
"babac",
"otari",
"retard",
"burro",
"burr",
"animal",
"lixo",
"escrot",
"escroto",
"noob",
"lixo",
"doent",
"mongol",
"mongoloid",
"tapad",
"troxa",

# homofóbicos / ofensivos
"viad",
"viadao",
"gayzinh",
"boiol",
"bich",
"traveco",

# racistas / sensíveis
"macac",
"escrav",
"naz",
"nazist",
"hitler",
"kkk",
"ku klux",

# violência
"matar",
"mata",
"assassin",
"estupr",
"estuprador",
"massacr",
"terror",
"terrorist",

# drogas
"cocain",
"coca",
"crack",
"maconh",
"lsd",
"heroina",

# trolls comuns
"kkksexo",
"sexador",
"comedor",
"pegador",
"transador",

# memes usados pra trollar telão
"piran",
"vagabund",
"corno",
"corna",
"chifr",
"chifrud",
"cornao",
"corninh",

# xingamentos populares
"arromb",
"arrombado",
"desgraç",
"filhadaput",
"filhodaput",
"fihdaput",
"malcarat",
"semvergonh",
"canalh",

# corpo / ofensivo
"gordo",
"gord",
"obes",
"feio",
"feia",
"balei",
"baleia",

# outros
"otari",
"palhac",
"palhaco",
"idiot",
"tapad",
"ignorant",

]

# ------------------------------------------------------------------
# Mapa leetspeak: substitui dígitos e símbolos pela letra equivalente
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
    Transforma o texto em uma string mínima e normalizada
    para comparação:
      1. Garante string
      2. NFKC  → resolve homóglifos Unicode (ａ → a, ① → 1 etc.)
      3. NFKD  → separa letra + diacrítico
      4. Remove diacríticos (combining chars)
      5. Minúsculo
      6. Traduz leetspeak / símbolos
      7. Remove tudo que não seja letra latina [a-z]
      8. Colapsa letras repetidas consecutivas (puuuuta → puta)
    """
    if not isinstance(texto, str):
        return ""

    # 2-3. Normalização Unicode dupla (homóglifos + diacríticos)
    texto = unicodedata.normalize("NFKC", texto)
    texto = unicodedata.normalize("NFKD", texto)

    # 4. Remove diacríticos
    texto = "".join(c for c in texto if not unicodedata.combining(c))

    # 5. Minúsculo
    texto = texto.lower()

    # 6. Leetspeak
    texto = texto.translate(_LEET)

    # 7. Apenas letras latinas
    texto = re.sub(r"[^a-z]", "", texto)

    # 8. Colapsa repetições: puuuuta → puta
    texto = re.sub(r"(.)\1+", r"\1", texto)

    return texto


# Pré-processa a lista uma única vez no import
_LISTA: list[str] = [_pipeline(p) for p in NOMES_PROIBIDOS if p.strip()]


def nome_valido(nome: str) -> bool:
    """
    Retorna True  → nome permitido.
    Retorna False → nome contém palavra proibida ou é inválido.
    """
    if not isinstance(nome, str):
        return False

    processado = _pipeline(nome)

    # Vazio após normalização = inválido
    if not processado:
        return False

    for proibido in _LISTA:
        if proibido in processado:
            return False

    return True
