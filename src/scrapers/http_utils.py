"""Utilidades HTTP compartidas por los monitores (validacion de URLs)."""

import ipaddress
import socket
from urllib.parse import urlparse


def is_safe_url(url: str) -> bool:
    """Valida que una URL sea segura para solicitar (mitigacion SSRF).

    Rechaza esquemas que no sean http/https y hosts que resuelvan a
    direcciones privadas, de loopback o reservadas.
    """
    if not url or not isinstance(url, str):
        return False

    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https'):
        return False

    host = parsed.hostname
    if not host:
        return False

    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        # No se puede resolver: se deja pasar y requests fallara de forma
        # controlada con un error de conexion registrado por el llamante.
        return True

    for info in infos:
        addr = info[4][0]
        try:
            ip = ipaddress.ip_address(addr)
        except ValueError:
            continue
        if (ip.is_private or ip.is_loopback or ip.is_link_local
                or ip.is_reserved or ip.is_multicast or ip.is_unspecified):
            return False

    return True
