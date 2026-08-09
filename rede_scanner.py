"""
rede_scanner.py
-------------------------------------------------------------------------
Descoberta de dispositivos na rede local, SEM depender da API/software
do roteador.

Como funciona:
  - Descoberta: manda requisições ARP em broadcast pra faixa de IP da
    rede (detectada automaticamente) e escuta quem responde. Quem
    responde está na rede — simples assim.
  - Fabricante: os 3 primeiros pares do MAC (o "OUI") identificam o
    fabricante. Usamos a lib mac-vendor-lookup, que baixa uma base
    local na primeira execução e depois funciona offline.

IMPORTANTE:
  - Escanear (ARP scan) uma rede de terceiros sem autorização é
    ilegal — só rode isso na rede que você administra.
  - O ARP scan precisa rodar com privilégios de administrador/root
    (Linux/Mac: sudo; Windows: executar como Administrador) porque
    manipula pacotes ARP brutos.
  - No Windows, o Scapy exige o Npcap instalado (https://npcap.com).
-------------------------------------------------------------------------
"""

import os
import socket
import threading
import ipaddress
from datetime import datetime, timezone

from scapy.all import ARP, Ether, srp, conf

from mac_vendor_lookup import MacLookup, VendorNotFoundError

try:
    import netifaces
    _TEM_NETIFACES = True
except ImportError:
    _TEM_NETIFACES = False


NOMES_FILE = os.path.join(os.path.dirname(__file__), "dispositivos_nomes.txt")

_lock = threading.Lock()
_ultimo_scan = []      # cache do último resultado, pra tabela de tráfego reaproveitar

_mac_lookup = MacLookup()
try:
    _mac_lookup.load_vendors()
except Exception:
    # Primeira execução: ainda não baixou a base OUI local.
    try:
        _mac_lookup.update_vendors()
    except Exception:
        pass  # segue sem fabricante se não houver internet nem cache


# -------------------------------------------------------------------
# Nomes personalizados (armazenados em .txt, formato "MAC=nome")
# -------------------------------------------------------------------
def carregar_nomes():
    nomes = {}
    if os.path.exists(NOMES_FILE):
        with open(NOMES_FILE, "r", encoding="utf-8") as f:
            for linha in f:
                linha = linha.strip()
                if not linha or "=" not in linha:
                    continue
                mac, nome = linha.split("=", 1)
                nomes[mac.strip().upper()] = nome.strip()
    return nomes


def salvar_nome(mac, nome):
    mac = mac.strip().upper()
    with _lock:
        nomes = carregar_nomes()
        if nome:
            nomes[mac] = nome
        else:
            nomes.pop(mac, None)
        with open(NOMES_FILE, "w", encoding="utf-8") as f:
            for m, n in sorted(nomes.items()):
                f.write(f"{m}={n}\n")


# -------------------------------------------------------------------
# Identificação de fabricante e hostname (melhor esforço)
# -------------------------------------------------------------------
def _fabricante(mac):
    try:
        return _mac_lookup.lookup(mac)
    except (VendorNotFoundError, KeyError):
        return None
    except Exception:
        return None


def _hostname(ip):
    """Tenta resolver um nome local pro IP (nem todo roteador expõe isso)."""
    try:
        socket.setdefaulttimeout(0.3)
        nome, _, _ = socket.gethostbyaddr(ip)
        return nome
    except Exception:
        return None


# -------------------------------------------------------------------
# Descoberta automática do CIDR da rede local
# -------------------------------------------------------------------
def _obter_ip_local_ativo():
    """
    Descobre o IP local que o próprio sistema operacional usaria pra
    sair pra internet — independente de qual interface é (Ethernet,
    Wi-Fi, virtual, etc). Não gera tráfego de verdade: é um socket UDP
    "connect" (UDP não faz handshake, então isso só consulta a tabela
    de rotas do kernel).
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(0.5)
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return None


def detectar_cidr():
    """
    Descobre sozinho a faixa CIDR da rede local (ex: '192.168.0.0/24').

    Estratégia (em ordem):
      1) Pergunta ao SO qual IP local seria usado pra sair pra
         internet (funciona igual pra Ethernet, Wi-Fi, etc — não
         depende de identificar "a interface padrão" por nome/gateway,
         que é onde a detecção antiga falhava em algumas máquinas).
      2) Com esse IP em mãos, procura a máscara de sub-rede real:
         a) via netifaces, varrendo todas as interfaces até achar a
            que tem esse IP;
         b) se netifaces não estiver instalado (ou não achar), varre
            a tabela de rotas do próprio Scapy procurando a rede que
            contém esse IP.
      3) Se nada disso resolver a máscara, assume /24 em cima do IP
         (comportamento mais comum em redes domésticas/pequenas).
    """
    ip_local = _obter_ip_local_ativo()

    if not ip_local:
        raise RuntimeError(
            "Não foi possível detectar a rede local automaticamente: "
            "nenhuma interface de rede parece estar ativa/conectada."
        )

    mascara = None
    if _TEM_NETIFACES:
        mascara = _mascara_via_netifaces(ip_local)
    if not mascara:
        mascara = _mascara_via_scapy(ip_local)

    if mascara:
        rede = ipaddress.IPv4Network(f"{ip_local}/{mascara}", strict=False)
    else:
        # Fallback final: assume /24 em cima do IP detectado.
        rede = ipaddress.IPv4Network(f"{ip_local}/24", strict=False)

    return str(rede)


def _mascara_via_netifaces(ip_local):
    try:
        for iface in netifaces.interfaces():
            enderecos = netifaces.ifaddresses(iface).get(netifaces.AF_INET, [])
            for info in enderecos:
                if info.get("addr") == ip_local:
                    return info.get("netmask")
    except Exception:
        pass
    return None


def _mascara_via_scapy(ip_local):
    try:
        ip_alvo = ipaddress.IPv4Address(ip_local)
        for rede, mascara, gw, ifname, ip_iface, metric in conf.route.routes:
            if rede in (0, 0xFFFFFFFF):
                continue
            rede_ip = str(ipaddress.IPv4Address(rede))
            mascara_ip = str(ipaddress.IPv4Address(mascara))
            if rede_ip.startswith("127.") or rede_ip == "0.0.0.0":
                continue
            try:
                net = ipaddress.IPv4Network(f"{rede_ip}/{mascara_ip}", strict=False)
            except ValueError:
                continue
            if ip_alvo in net:
                return mascara_ip
    except Exception:
        pass
    return None


# -------------------------------------------------------------------
# Descoberta (ARP scan)
# -------------------------------------------------------------------
def escanear_rede(timeout=2, cidr=None):
    """
    Varre a rede local com ARP e devolve a lista de dispositivos
    encontrados: mac, ip, fabricante, modelo (hostname, quando
    disponível) e nome personalizado.

    O CIDR é detectado automaticamente. Se quiser forçar uma faixa
    específica, passe `cidr="192.168.1.0/24"` manualmente.
    """
    faixa = cidr or detectar_cidr()

    pacote = Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=faixa)
    respostas = srp(pacote, timeout=timeout, verbose=False)[0]

    nomes = carregar_nomes()
    gateway_ip = conf.route.route("0.0.0.0")[2]

    dispositivos = []
    for _, recebido in respostas:
        mac = recebido.hwsrc.upper()
        ip = recebido.psrc
        dispositivos.append({
            "mac": mac,
            "ip": ip,
            "nome": nomes.get(mac, ""),
            "fabricante": _fabricante(mac),
            "modelo": _hostname(ip),
            "gateway": ip == gateway_ip,
            "atualizado_em": datetime.now(timezone.utc).isoformat(),
        })

    with _lock:
        global _ultimo_scan
        _ultimo_scan = dispositivos

    return dispositivos


def ultimo_scan():
    return list(_ultimo_scan)