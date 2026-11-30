import smtplib
import logging
import os
from html import escape as html_escape
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class Notifier:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.enabled = config.get('enabled', False)
        self.email_config = config.get('email', {})
    
    def send_notification(self, publications: List[Dict[str, Any]],
                          changed: List[Dict[str, Any]] = None) -> bool:
        """Send notification about new publications and detected changes."""
        changed = changed or []
        if not self.enabled:
            logger.info("Notificaciones deshabilitadas")
            return False
        
        if not publications and not changed:
            logger.info("No hay publicaciones ni cambios para notificar")
            return False
        
        try:
            total = len(publications) + len(changed)
            subject = f"Novedades Normativas ({total})"
            body = self._format_email_body(publications, changed)
            
            return self._send_email(subject, body)
        except Exception as e:
            logger.error(f"Error al enviar notificación: {e}")
            return False
    
    def _format_email_body(self, publications: List[Dict[str, Any]],
                           changed: List[Dict[str, Any]] = None) -> str:
        """Format email body with publications"""
        body = """
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; }
        .header { background-color: #2c3e50; color: white; padding: 20px; }
        .pub { border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px; }
        .source { font-weight: bold; color: #3498db; }
        .category { background-color: #ecf0f1; padding: 3px 8px; border-radius: 3px; font-size: 12px; }
        .date { color: #7f8c8d; font-size: 12px; }
    </style>
</head>
<body>
    <div class="header">
        <h2>Legislación Monitor - Novedades</h2>
    </div>
"""
        changed = changed or []

        def _render(pub):
            safe_url = html_escape(pub.get('url', '#'), quote=True)
            return f"""
    <div class="pub">
        <span class="source">{html_escape(pub.get('source', 'N/A').upper())}</span>
        <span class="category">{html_escape(pub.get('category', 'N/A'))}</span>
        <h3>{html_escape(pub.get('title', 'Sin título'))}</h3>
        <p class="date">Fecha: {html_escape(pub.get('date', 'N/A'))}</p>
        <p>{html_escape(pub.get('summary', 'Sin descripción'))}</p>
        <p><a href="{safe_url}">Ver publicación completa</a></p>
    </div>
"""

        if publications:
            body += "<p>Se han detectado las siguientes nuevas publicaciones normativas:</p>"
            for pub in publications:
                body += _render(pub)

        if changed:
            body += "<h3>Cambios detectados en normas existentes</h3>"
            for pub in changed:
                body += _render(pub)
        
        body += """
    <hr>
    <p style="color: #7f8c8d; font-size: 12px;">
        Este mensaje ha sido enviado automáticamente por Legislación Monitor.
        Para configurar las notificaciones, edite el archivo config.yaml
    </p>
</body>
</html>
"""
        return body
    
    def _send_email(self, subject: str, body: str) -> bool:
        """Send email via SMTP"""
        smtp_server = self.email_config.get('smtp_server')
        smtp_port = self.email_config.get('smtp_port', 587)
        use_tls = self.email_config.get('use_tls', True)
        sender = self.email_config.get('sender')
        recipients = self.email_config.get('recipients', [])
        
        if not all([smtp_server, sender, recipients]):
            logger.error("Configuración de email incompleta")
            return False
        
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = sender
            msg['To'] = ', '.join(recipients)
            
            msg.attach(MIMEText(body, 'html'))
            
            server = smtplib.SMTP(smtp_server, smtp_port)
            if use_tls:
                server.starttls()
            
            password = os.environ.get('SMTP_PASSWORD') or self.email_config.get('password')
            if password:
                server.login(sender, password)
            
            server.sendmail(sender, recipients, msg.as_string())
            server.quit()
            
            logger.info(f"Notificación enviada a {len(recipients)} destinatarios")
            return True
            
        except Exception as e:
            logger.error(f"Error al enviar email: {e}")
            return False
