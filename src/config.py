import yaml
import os
from typing import Any, Optional

# Lista canonica de categorias monitoreadas. Fuente unica para evitar
# duplicar la lista en main.py, web/app.py y la configuracion por defecto.
DEFAULT_CATEGORIES = [
    'medio_ambiente', 'residuos', 'cambio_climatico',
    'ciberseguridad', 'privacidad', 'seguridad_informacion'
]

# Marcos de gestion (apps ISO/ENS) que exigen vigilancia de requisitos legales.
MARCOS = [
    'ISO9001', 'ISO14001', 'ISO27001', 'ISO27701',
    'ISO42001', 'ENS', 'TISAX', 'RGPD',
]

# Marcos transversales: aplican a TODAS las normas por su naturaleza.
# ISO9001 exige identificar todos los requisitos legales del producto/servicio;
# ISO42001 (IA) cruza con privacidad, seguridad y gobernanza.
MARCOS_TRANSVERSALES = ['ISO9001', 'ISO42001']

# Mapeo por defecto categoria -> marcos "naturales" (sin los transversales).
# Al anadir una ley nueva basta con ponerle su 'category' y queda clasificada.
# Se puede sobrescribir por norma con un campo explicito 'marcos' en config.yaml.
CATEGORIA_MARCOS = {
    'medio_ambiente': ['ISO14001'],
    'residuos': ['ISO14001'],
    'cambio_climatico': ['ISO14001'],
    'ciberseguridad': ['ISO27001', 'ENS', 'TISAX'],
    'seguridad_informacion': ['ISO27001', 'ENS', 'TISAX'],
    'privacidad': ['RGPD', 'ISO27701'],
}


def marcos_de_norma(norma: dict) -> list:
    """Devuelve los marcos que exigen vigilar una norma.

    Usa el campo 'marcos' de la norma si esta definido (override manual);
    en caso contrario lo deduce de su 'category'. Siempre anade los marcos
    transversales (ISO9001, ISO42001). Resultado ordenado y sin duplicados.
    """
    explicit = norma.get('marcos')
    if explicit:
        base = list(explicit)
    else:
        base = list(CATEGORIA_MARCOS.get(norma.get('category', ''), []))
    for m in MARCOS_TRANSVERSALES:
        if m not in base:
            base.append(m)
    # Ordenar segun el orden canonico de MARCOS
    return sorted(base, key=lambda m: MARCOS.index(m) if m in MARCOS else 99)


def marcos_de_categoria(category: str) -> list:
    """Marcos aplicables a una categoria (sin override por norma).

    Util para vistas que solo disponen de la categoria (p. ej. la BD).
    Incluye siempre los marcos transversales.
    """
    base = list(CATEGORIA_MARCOS.get(category or '', []))
    for m in MARCOS_TRANSVERSALES:
        if m not in base:
            base.append(m)
    return sorted(base, key=lambda m: MARCOS.index(m) if m in MARCOS else 99)


def categorias_de_marco(marco: str) -> list:
    """Categorias cuyas normas aplican a un marco dado."""
    if marco in MARCOS_TRANSVERSALES:
        # Transversal: aplica a todas las categorias
        return list(DEFAULT_CATEGORIES)
    return [cat for cat, marcos in CATEGORIA_MARCOS.items() if marco in marcos]


class Config:
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self._config = self._load_config()
    
    def _load_config(self) -> dict:
        """Load configuration from YAML file"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return self._default_config()
    
    def _default_config(self) -> dict:
        """Return default configuration when no YAML file exists."""
        return {
            'database': {
                'type': 'sqlite',
                'path': 'data/publications.db'
            },
            'notifications': {
                'enabled': False,
                'email': {
                    'smtp_server': 'smtp.gmail.com',
                    'smtp_port': 587,
                    'use_tls': True,
                    'sender': '',
                    'recipients': []
                }
            },
            'check_interval': 3600,
            'categorias': list(DEFAULT_CATEGORIES),
            'normas': [],
            'alertas': [],
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-separated key.
        
        Examples:
            config.get('database.path')
            config.get('notifications.email.smtp_server')
        """
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default
    
    def save(self):
        """Save configuration to file"""
        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self._config, f, default_flow_style=False, allow_unicode=True)
