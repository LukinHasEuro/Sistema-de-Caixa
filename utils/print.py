# utils/print.py
import os

def imprimir_codigo(codigo):
    with open("log_impressoes.txt", "a") as f:
        f.write(f"Impressora acionada para o código: {codigo}\n")
    print(f"DEBUG: Enviado para impressora -> {codigo}")