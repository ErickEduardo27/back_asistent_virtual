import os
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader
from django.conf import settings

# Configura tu API Key en settings.py o .env
os.environ["OPENAI_API_KEY"] = settings.OPENAI_API_KEY

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# --- FUNCIÓN 1: CLASIFICADOR ---
def clasificar_intencion(texto_usuario):
    """
    Analiza el texto y decide si es un ticket o una consulta al RAG.
    """
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Eres un asistente de triaje. Clasifica el mensaje en una de estas categorías: "
                   "SOPORTE, CITAS, CONSULTA_GENERAL. "
                   "Responde SOLO con la palabra de la categoría."),
        ("user", "{input}")
    ])
    
    chain = prompt | llm
    respuesta = chain.invoke({"input": texto_usuario})
    
    # Limpieza básica para asegurar que coincida con tus modelos
    categoria = respuesta.content.strip().upper()
    return categoria

# --- FUNCIÓN 2: SISTEMA RAG ---
def consultar_rag(pregunta):
    """
    Busca en la base de datos vectorial y responde.
    NOTA: Asume que ya tienes un índice FAISS creado (ver paso extra abajo).
    """
    try:
        embeddings = OpenAIEmbeddings()
        # Cargamos el índice vectorial local (previamente guardado)
        vector_store = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)
        
        # Búsqueda de similitud
        docs = vector_store.similarity_search(pregunta, k=3)
        contexto = "\n\n".join([d.page_content for d in docs])
        
        # Generar respuesta con contexto
        prompt_rag = ChatPromptTemplate.from_messages([
            ("system", "Responde la pregunta basándote solo en el siguiente contexto:\n\n{contexto}"),
            ("user", "{pregunta}")
        ])
        
        chain = prompt_rag | llm
        respuesta = chain.invoke({"contexto": contexto, "pregunta": pregunta})
        return respuesta.content
        
    except Exception as e:
        return f"Error consultando la base de conocimiento: {str(e)}"

# --- EXTRA: PROCESAR PDF (Ejecutar al subir archivo) ---
def procesar_pdf_a_vector(ruta_pdf):
    loader = PyPDFLoader(ruta_pdf)
    pages = loader.load_and_split()
    embeddings = OpenAIEmbeddings()
    
    # Crea o actualiza el índice
    if os.path.exists("faiss_index"):
        db = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)
        db.add_documents(pages)
    else:
        db = FAISS.from_documents(pages, embeddings)
        
    db.save_local("faiss_index")
    return True