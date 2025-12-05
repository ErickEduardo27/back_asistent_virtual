import requests
from django.conf import settings
import json

""" def enviar_mensaje_meta(telefono, texto):
    url = f"{settings.META_API_URL}/{settings.META_PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {settings.META_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": telefono,
        "type": "text",
        "text": {"body": texto}
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
    except Exception as e:
        print(f"Error enviando a Meta: {e}") """

def enviar_mensaje_meta(telefono, texto):
    # --- MODO DEBUG / POSTMAN ---
    # Si no tengo token configurado o quiero probar local, solo imprimo
    if not getattr(settings, 'META_ACCESS_TOKEN', None) or settings.DEBUG:
        print(f"\n[SIMULACIÓN META] Enviando a {telefono}:")
        print(f"🤖 BOT DICE: {texto}\n")
        return True

    # --- MODO PRODUCCIÓN (Cuando ya tengas WhatsApp) ---
    url = f"{settings.META_API_URL}/{settings.META_PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {settings.META_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": telefono,
        "type": "text",
        "text": {"body": texto}
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
    except Exception as e:
        print(f"Error real enviando a Meta: {e}")
        

def marcar_como_leido(message_id):
    # Buena práctica: quita el check gris y pone el azul (o recibido)
    url = f"{settings.META_API_URL}/{settings.META_PHONE_ID}/messages"
    headers = {"Authorization": f"Bearer {settings.META_ACCESS_TOKEN}"}
    data = {
        "messaging_product": "whatsapp",
        "status": "read",
        "message_id": message_id
    }
    requests.post(url, headers=headers, json=data)