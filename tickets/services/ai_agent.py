import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.tools import tool
from ..models import Consulta, SubConsulta, Ticket, HistorialChat

# 1. Definir la herramienta que la IA puede "usar"
@tool
def herramienta_crear_ticket(Consulta_nombre: str, SubConsulta_nombre: str, resumen: str):
    """
    Úsala SOLO cuando el usuario haya confirmado el problema y tengas clara la categoría y subcategoría.
    Devuelve el ID del ticket creado.
    """
    try:
        cat_obj = Consulta.objects.get(nombre__iexact=Consulta_nombre)
        sub_obj = SubConsulta.objects.get(nombre__iexact=SubConsulta_nombre, Consulta=cat_obj)
        
        # Aquí crearíamos el ticket real vinculado al usuario (se pasaría como argumento extra idealmente)
        ticket = Ticket.objects.create(
            usuario="usuario_whatsapp", # Esto deberías pasarlo dinámicamente
            Consulta=cat_obj,
            SubConsulta=sub_obj,
            resumen_problema=resumen
        )
        return f"Ticket creado exitosamente con ID #{ticket.id}. Categoría: {cat_obj.nombre}"
    except Exception as e:
        return f"Error creando ticket: {str(e)}. Verifica que la categoría y subcategoría existan."

# 2. Función principal del Chatbot
def procesar_mensaje_usuario(session_id, mensaje_usuario):
    # A. Recuperar Historial
    chat_obj, created = HistorialChat.objects.get_or_create(session_id=session_id)
    mensajes_db = chat_obj.historial_json
    
    # B. Construir contexto de Categorías dinámicamente
    # Esto es vital: La IA necesita saber qué opciones existen en tu DB hoy.
    estructura_Consultas = ""
    for cat in Consulta.objects.all():
        subs = ", ".join([s.nombre for s in cat.subconsultas.all()])
        estructura_Consultas += f"- Categoría: {cat.nombre} (Subcategorías: {subs})\n"

    system_prompt = f"""
    Eres un asistente de soporte experto. Tu objetivo es clasificar el problema del usuario 
    y crear un ticket.
    
    Tus categorías disponibles son:
    {estructura_Consultas}
    
    REGLAS:
    1. Si el usuario saluda, saluda y pregunta en qué puedes ayudar.
    2. Si el usuario describe un problema, analiza si encaja en una Categoría y Subcategoría.
    3. Si NO estás seguro o es ambiguo, haz preguntas de seguimiento para clarificar.
    4. SOLO cuando tengas claro el problema, la categoría y la subcategoría, invoca la herramienta 'herramienta_crear_ticket'.
    5. No inventes categorías que no están en la lista.
    """

    # C. Reconstruir mensajes para LangChain
    mensajes_langchain = [SystemMessage(content=system_prompt)]
    for msg in mensajes_db:
        if msg['role'] == 'user':
            mensajes_langchain.append(HumanMessage(content=msg['content']))
        elif msg['role'] == 'ai':
            mensajes_langchain.append(AIMessage(content=msg['content']))
            
    mensajes_langchain.append(HumanMessage(content=mensaje_usuario))

    # D. Invocar al LLM con la herramienta atada
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    llm_con_tools = llm.bind_tools([herramienta_crear_ticket])
    
    respuesta_ai = llm_con_tools.invoke(mensajes_langchain)

    # E. Lógica de Decisión: ¿Habló o Actuó?
    respuesta_texto = ""
    
    if respuesta_ai.tool_calls:
        # ¡La IA decidió crear el ticket!
        for tool_call in respuesta_ai.tool_calls:
            if tool_call["name"] == "herramienta_crear_ticket":
                # Ejecutamos la función real
                args = tool_call["args"]
                resultado = herramienta_crear_ticket.invoke(args)
                respuesta_texto = resultado # "Ticket creado con ID #..."
                
                # Opcional: Limpiar historial tras crear ticket
                # chat_obj.historial_json = [] 
    else:
        # La IA solo respondió con texto (sigue conversando)
        respuesta_texto = respuesta_ai.content

    # F. Guardar nuevo estado en DB
    mensajes_db.append({"role": "user", "content": mensaje_usuario})
    mensajes_db.append({"role": "ai", "content": respuesta_texto})
    chat_obj.historial_json = mensajes_db
    chat_obj.save()

    return respuesta_texto