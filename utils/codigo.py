import random
import string

def gerar_codigo():
    return ''.join(random.choices(string.digits, k=4))
