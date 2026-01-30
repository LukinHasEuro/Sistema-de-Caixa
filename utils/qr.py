import qrcode
import os

def gerar_qr(conteudo, pedido_id):
    pasta = "static/qr"
    os.makedirs(pasta, exist_ok=True)

    caminho = f"{pasta}/pix_{pedido_id}.png"
    img = qrcode.make(conteudo)
    img.save(caminho)

    return caminho
