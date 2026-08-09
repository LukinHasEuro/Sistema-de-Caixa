from flask import Blueprint, render_template, request, jsonify

import rede_scanner

rede_bp = Blueprint("rede", __name__, url_prefix="/admin/rede")


@rede_bp.route("/")
def index():
    return render_template("admin/rede.html")


@rede_bp.route("/dispositivos")
def api_listar_dispositivos():
    """Dispara um novo ARP scan e devolve a lista atual de dispositivos."""
    try:
        dispositivos = rede_scanner.escanear_rede()
        return jsonify(dispositivos)
    except PermissionError:
        return jsonify({
            "erro": "Sem permissão para escanear a rede. Rode o servidor "
                    "como administrador/root."
        }), 500
    except Exception as e:
        return jsonify({"erro": f"Falha ao escanear a rede: {e}"}), 500


@rede_bp.route("/dispositivos/<mac>/nome", methods=["POST"])
def api_renomear_dispositivo(mac):
    dados = request.get_json(silent=True) or {}
    nome = (dados.get("nome") or "").strip()
    rede_scanner.salvar_nome(mac, nome)
    return jsonify({"ok": True, "mac": mac.upper(), "nome": nome})


@rede_bp.route("/dispositivos/<mac>/bloquear", methods=["POST"])
def api_bloquear_dispositivo(mac):
    dados = request.get_json(silent=True) or {}
    ip = dados.get("ip")
    if not ip:
        return jsonify({"erro": "IP do dispositivo é obrigatório para bloquear."}), 400
    rede_scanner.bloquear(mac, ip)
    return jsonify({"ok": True, "mac": mac.upper(), "status": "bloqueado"})


@rede_bp.route("/dispositivos/<mac>/desbloquear", methods=["POST"])
def api_desbloquear_dispositivo(mac):
    rede_scanner.desbloquear(mac)
    return jsonify({"ok": True, "mac": mac.upper(), "status": "ativo"})