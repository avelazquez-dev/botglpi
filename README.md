# Bot de Tickets para Soporte (GLPI)

Programa de escritorio hecho en Python con CustomTkinter para mandar tickets de soporte por correo a GLPI.

## Qué hace
- Permite elegir el tipo de problema (Windows, WiFi, SAP, Infraestructura, etc.).
- Agrega automáticamente el usuario, nombre de PC e IP.
- Permite adjuntar una captura o PDF.
- Envía el correo con una etiqueta según el área responsable.

## Cómo probarlo
1. Instalar dependencias:
   pip install customtkinter
2. Configurar las variables de entorno SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASSWORD y GLPI_EMAIL.
3. Ejecutar:
   python elbotglpi.py
