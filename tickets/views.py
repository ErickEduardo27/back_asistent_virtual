from django.http import HttpResponse, JsonResponse
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate
from django.db.models import Q
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView
from .models import (
    Usuario, TipoCliente, Cliente, Consulta, SubConsulta, Componente, Perfil, PerfilComponente, PerfilUsuario,
    Priority, TicketStatus, Channel, Team, Agent, Category, SLAPolicy,
    Ticket, TicketParticipant, EventKind, TicketEvent, TicketComment,
    TicketAttachment, SatisfactionSurvey, ChatPlatform, ChatSession,
    ChatMessage, TicketSourceLink, Contact, ContactMessage
)
from .serializers import (
    UsuarioSerializer, UsuarioCreateSerializer, TipoClienteSerializer, ClienteSerializer, 
    ConsultaSerializer, SubConsultaSerializer, ComponenteSerializer, PerfilSerializer, 
    PerfilComponenteSerializer, PerfilUsuarioSerializer,
    UsuarioListSerializer, ClienteListSerializer, PerfilListSerializer,
    PrioritySerializer, TicketStatusSerializer, ChannelSerializer, EventKindSerializer, ChatPlatformSerializer,
    TeamSerializer, TeamListSerializer, AgentSerializer, AgentListSerializer,
    CategorySerializer, CategoryListSerializer, SLAPolicySerializer,
    TicketSerializer, TicketListSerializer, TicketCreateSerializer,
    TicketParticipantSerializer, TicketEventSerializer, TicketCommentSerializer,
    TicketAttachmentSerializer, SatisfactionSurveySerializer,
    ChatSessionSerializer, ChatMessageSerializer, TicketSourceLinkSerializer
)
import requests
from .services.services import clasificar_intencion, consultar_rag
from .services.ai_agent import procesar_mensaje_usuario

import json
import threading
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .utils import enviar_mensaje_meta, marcar_como_leido
from .services.ai_agent import procesar_mensaje_usuario # Tu lógica de LangChain
# ==================== VISTAS DE AUTENTICACIÓN ====================

class RegisterView(APIView):
    """Vista para registro de usuarios"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UsuarioCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)
            
            # Obtener perfiles y componentes del usuario (inicialmente vacíos)
            perfiles_con_componentes = user.get_perfiles_con_componentes()
            todos_los_componentes = user.get_componentes()
            
            return Response({
                'message': 'Usuario creado exitosamente',
                'token': token.key,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'nombre': user.nombre,
                    'email': user.email,
                    'estado': user.estado
                },
                'perfiles': perfiles_con_componentes,
                'componentes': [
                    {
                        'id': comp.id,
                        'nombre': comp.nombre,
                        'descripcion': comp.descripcion
                    } for comp in todos_los_componentes
                ]
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """Vista para login de usuarios"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password:
            return Response(
                {'error': 'Email y contraseña son requeridos'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = authenticate(username=email, password=password)
        if user:
            token, created = Token.objects.get_or_create(user=user)
            
            # Obtener perfiles y componentes del usuario
            perfiles_con_componentes = user.get_perfiles_con_componentes()
            todos_los_componentes = user.get_componentes()
            
            # Obtener el cliente asociado al usuario
            cliente = user.usuario.first() if hasattr(user, 'usuario') else None
            cliente_id = cliente.id if cliente else None
            
            return Response({
                'message': 'Login exitoso',
                'token': token.key,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'nombre': user.nombre,
                    'email': user.email,
                    'estado': user.estado,
                    'is_staff': user.is_staff,
                    'cliente_id': cliente_id
                },
                'perfiles': perfiles_con_componentes,
                'componentes': [
                    {
                        'id': comp.id,
                        'nombre': comp.nombre,
                        'descripcion': comp.descripcion
                    } for comp in todos_los_componentes
                ]
            })
        else:
            return Response(
                {'error': 'Credenciales inválidas'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )


class LogoutView(APIView):
    """Vista para logout de usuarios"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            # Eliminar el token del usuario
            request.user.auth_token.delete()
            return Response({'message': 'Logout exitoso'}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': 'Error al hacer logout'}, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    """Vista para obtener el perfil del usuario autenticado"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UsuarioSerializer(request.user)
        
        # Obtener perfiles y componentes del usuario
        perfiles_con_componentes = request.user.get_perfiles_con_componentes()
        todos_los_componentes = request.user.get_componentes()
        
        response_data = serializer.data
        response_data['perfiles'] = perfiles_con_componentes
        response_data['componentes'] = [
            {
                'id': comp.id,
                'nombre': comp.nombre,
                'descripcion': comp.descripcion
            } for comp in todos_los_componentes
        ]
        
        return Response(response_data)
    
    def put(self, request):
        serializer = UsuarioSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Perfil actualizado exitosamente',
                'user': serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserComponentsView(APIView):
    """Vista para obtener componentes del usuario autenticado"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Obtener componentes del usuario autenticado"""
        componentes = request.user.get_componentes()
        return Response({
            'componentes': [
                {
                    'id': comp.id,
                    'nombre': comp.nombre,
                    'descripcion': comp.descripcion
                } for comp in componentes
            ]
        })


class UserProfilesView(APIView):
    """Vista para obtener perfiles del usuario autenticado"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Obtener perfiles del usuario autenticado con sus componentes"""
        perfiles_con_componentes = request.user.get_perfiles_con_componentes()
        return Response({
            'perfiles': perfiles_con_componentes
        })


# ==================== VIEWSETS CON AUTENTICACIÓN ====================

class UsuarioViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Usuario - REQUIERE AUTENTICACIÓN"""
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAuthenticated]
    ordering_fields = ['nombre', 'email', 'creado_en']  # Agregar campos ordenables
    ordering = ['nombre']  # Ordenamiento por defecto
    search_fields = ['nombre', 'email', 'username']  # Campos en los que buscar
    
    def get_serializer_class(self):
        if self.action == 'list':
            return UsuarioListSerializer
        elif self.action == 'create':
            return UsuarioCreateSerializer  # 👈 Usa el serializer correcto al crear
        return UsuarioSerializer
    
    @action(detail=False, methods=['get'])
    def activos(self, request):
        """Obtener usuarios activos"""
        usuarios = Usuario.objects.filter(estado=True)
        serializer = UsuarioListSerializer(usuarios, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar usuarios por nombre o email"""
        query = request.query_params.get('q', '')
        if query:
            usuarios = Usuario.objects.filter(
                Q(nombre__icontains=query) | Q(email__icontains=query)
            )
        else:
            usuarios = Usuario.objects.all()
        
        serializer = UsuarioListSerializer(usuarios, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def buscar_tipo(self, request):
        """Buscar usuarios por tipos de nombre de perfil"""
        nombre_perfil = request.query_params.get('nombre_perfil')
        if nombre_perfil:
            usuarios = Usuario.objects.filter(perfilusuario__perfil__nombre__icontains=nombre_perfil).distinct()
            serializer = UsuarioListSerializer(usuarios, many=True)
            return Response(serializer.data)
        return Response({'error': 'nombre_perfil es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class TipoClienteViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo TipoCliente - REQUIERE AUTENTICACIÓN"""
    queryset = TipoCliente.objects.all()
    serializer_class = TipoClienteSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['nombre']  # Campo para búsqueda
    
    @action(detail=False, methods=['get'])
    def activos(self, request):
        """Obtener tipos de cliente activos"""
        tipos = TipoCliente.objects.filter(estado=True)
        serializer = TipoClienteSerializer(tipos, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar tipos de cliente por nombre"""
        query = request.query_params.get('q', '')
        if query:
            tipos = TipoCliente.objects.filter(nombre__icontains=query)
        else:
            tipos = TipoCliente.objects.all()
        
        serializer = TipoClienteSerializer(tipos, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def clientes(self, request, pk=None):
        """Obtener clientes de un tipo específico"""
        tipo_cliente = self.get_object()
        clientes = tipo_cliente.clientes.all()
        serializer = ClienteSerializer(clientes, many=True)
        return Response(serializer.data)


class ClienteViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Cliente - REQUIERE AUTENTICACIÓN"""
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['nombre', 'email', 'dni', 'ruc']  # Campos para búsqueda
    ordering_fields = ['nombre', 'creado_en', 'email']  # Campos ordenables
    ordering = ['nombre']  # Ordenamiento por defecto
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ClienteListSerializer
        return ClienteSerializer

    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def buscar_por_dni(self, request):
        """Buscar cliente por DNI"""
        dni = request.query_params.get('dni')
        if not dni:
            return Response({'error': 'Debe enviar el parámetro dni'}, status=status.HTTP_400_BAD_REQUEST)
        
        cliente = Cliente.objects.filter(dni=dni).first()
        if cliente:
            serializer = ClienteSerializer(cliente)
            return Response({'existe': True, 'cliente': serializer.data})
        else:
            return Response({'existe': False, 'mensaje': 'Cliente no encontrado'})
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar clientes por nombre, RUC o email"""
        query = request.query_params.get('q', '')
        if query:
            clientes = Cliente.objects.filter(
                Q(nombre__icontains=query) | 
                Q(ruc__icontains=query) | 
                Q(email__icontains=query)
            )
        else:
            clientes = Cliente.objects.all()
        
        serializer = ClienteListSerializer(clientes, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_tipo(self, request):
        """Obtener clientes de un tipo específico"""
        tipo_cliente_id = request.query_params.get('tipo_cliente_id')
        if tipo_cliente_id:
            clientes = Cliente.objects.filter(tipo_cliente_id=tipo_cliente_id)
            serializer = ClienteListSerializer(clientes, many=True)
            return Response(serializer.data)
        return Response({'error': 'tipo_cliente_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class ConsultaViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Consulta - REQUIERE AUTENTICACIÓN"""
    queryset = Consulta.objects.all()
    serializer_class = ConsultaSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['nombre', 'descripcion']  # Campos para búsqueda
    ordering_fields = ['nombre', 'creado_en']  # Campos ordenables
    ordering = ['nombre']  # Ordenamiento por defecto
    
    @action(detail=False, methods=['get'])
    def activas(self, request):
        """Obtener consultas activas"""
        consultas = Consulta.objects.filter(estado=True)
        serializer = ConsultaSerializer(consultas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar consultas por nombre"""
        query = request.query_params.get('q', '')
        if query:
            consultas = Consulta.objects.filter(nombre__icontains=query)
        else:
            consultas = Consulta.objects.all()
        
        serializer = ConsultaSerializer(consultas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_tipo_cliente(self, request):
        """Obtener consultas de un tipo de cliente específico"""
        tipo_cliente_id = request.query_params.get('tipo_cliente_id')
        if tipo_cliente_id:
            consultas = Consulta.objects.filter(tipo_cliente_id=tipo_cliente_id)
            serializer = ConsultaSerializer(consultas, many=True)
            return Response(serializer.data)
        return Response({'error': 'tipo_cliente_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def subconsultas(self, request, pk=None):
        """Obtener subconsultas de una consulta específica"""
        consulta = self.get_object()
        subconsultas = consulta.subconsultas.all()
        serializer = SubConsultaSerializer(subconsultas, many=True)
        return Response(serializer.data)


class SubConsultaViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo SubConsulta - REQUIERE AUTENTICACIÓN"""
    queryset = SubConsulta.objects.all()
    serializer_class = SubConsultaSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['nombre', 'descripcion']  # Campos para búsqueda
    ordering_fields = ['nombre', 'creado_en']  # Campos ordenables
    ordering = ['nombre']  # Ordenamiento por defecto
    
    @action(detail=False, methods=['get'])
    def activas(self, request):
        """Obtener subconsultas activas"""
        subconsultas = SubConsulta.objects.filter(estado=True)
        serializer = SubConsultaSerializer(subconsultas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar subconsultas por nombre"""
        query = request.query_params.get('q', '')
        if query:
            subconsultas = SubConsulta.objects.filter(nombre__icontains=query)
        else:
            subconsultas = SubConsulta.objects.all()
        
        serializer = SubConsultaSerializer(subconsultas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_consulta(self, request):
        """Obtener subconsultas de una consulta específica"""
        consulta_id = request.query_params.get('consulta_id')
        if consulta_id:
            subconsultas = SubConsulta.objects.filter(consulta_id=consulta_id)
            serializer = SubConsultaSerializer(subconsultas, many=True)
            return Response(serializer.data)
        return Response({'error': 'consulta_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class ComponenteViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Componente - REQUIERE AUTENTICACIÓN"""
    queryset = Componente.objects.all()
    serializer_class = ComponenteSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['nombre', 'descripcion']  # Campos para búsqueda
    ordering_fields = ['nombre']  # Campos ordenables
    ordering = ['nombre']  # Ordenamiento por defecto
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar componentes por nombre"""
        query = request.query_params.get('q', '')
        if query:
            componentes = Componente.objects.filter(nombre__icontains=query)
        else:
            componentes = Componente.objects.all()
        
        serializer = ComponenteSerializer(componentes, many=True)
        return Response(serializer.data)


class PerfilViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Perfil - REQUIERE AUTENTICACIÓN"""
    queryset = Perfil.objects.all()
    serializer_class = PerfilSerializer
    permission_classes = [AllowAny]
    search_fields = ['nombre', 'descripcion']  # Campos para búsqueda
    ordering_fields = ['nombre']  # Campos ordenables
    ordering = ['nombre']  # Ordenamiento por defecto
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PerfilListSerializer
        return PerfilSerializer
    
    @action(detail=True, methods=['post'])
    def asignar_componente(self, request, pk=None):
        """Asignar un componente a un perfil"""
        perfil = self.get_object()
        componente_id = request.data.get('componente_id')
        
        if not componente_id:
            return Response(
                {'error': 'componente_id es requerido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            componente = Componente.objects.get(id=componente_id)
            PerfilComponente.objects.create(perfil=perfil, componente=componente)
            return Response({'message': 'Componente asignado correctamente'})
        except Componente.DoesNotExist:
            return Response(
                {'error': 'Componente no encontrado'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['delete'])
    def remover_componente(self, request, pk=None):
        """Remover un componente de un perfil"""
        perfil = self.get_object()
        componente_id = request.data.get('componente_id')
        
        if not componente_id:
            return Response(
                {'error': 'componente_id es requerido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            perfil_componente = PerfilComponente.objects.get(
                perfil=perfil, 
                componente_id=componente_id
            )
            perfil_componente.delete()
            return Response({'message': 'Componente removido correctamente'})
        except PerfilComponente.DoesNotExist:
            return Response(
                {'error': 'Relación no encontrada'}, 
                status=status.HTTP_404_NOT_FOUND
            )


class PerfilComponenteViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo PerfilComponente - REQUIERE AUTENTICACIÓN"""
    queryset = PerfilComponente.objects.all()
    serializer_class = PerfilComponenteSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def por_perfil(self, request):
        """Obtener componentes de un perfil específico"""
        perfil_id = request.query_params.get('perfil_id')
        if perfil_id:
            relaciones = PerfilComponente.objects.filter(perfil_id=perfil_id)
            serializer = PerfilComponenteSerializer(relaciones, many=True)
            return Response(serializer.data)
        return Response({'error': 'perfil_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def por_componente(self, request):
        """Obtener perfiles de un componente específico"""
        componente_id = request.query_params.get('componente_id')
        if componente_id:
            relaciones = PerfilComponente.objects.filter(componente_id=componente_id)
            serializer = PerfilComponenteSerializer(relaciones, many=True)
            return Response(serializer.data)
        return Response({'error': 'componente_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class PerfilUsuarioViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo PerfilUsuario - REQUIERE AUTENTICACIÓN"""
    queryset = PerfilUsuario.objects.all()
    serializer_class = PerfilUsuarioSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def por_usuario(self, request):
        """Obtener perfiles de un usuario específico"""
        usuario_id = request.query_params.get('usuario_id')
        if usuario_id:
            relaciones = PerfilUsuario.objects.filter(usuario_id=usuario_id)
            serializer = PerfilUsuarioSerializer(relaciones, many=True)
            return Response(serializer.data)
        return Response({'error': 'usuario_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def por_perfil(self, request):
        """Obtener usuarios de un perfil específico"""
        perfil_id = request.query_params.get('perfil_id')
        if perfil_id:
            relaciones = PerfilUsuario.objects.filter(perfil_id=perfil_id)
            serializer = PerfilUsuarioSerializer(relaciones, many=True)
            return Response(serializer.data)
        return Response({'error': 'perfil_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


def consultar_dni(request):
    """
    Consulta el DNI en el API externo de RENIEC
    """
    numero_dni = request.GET.get('numero')
    if not numero_dni:
        return JsonResponse({'error': 'Número de DNI no proporcionado'}, status=400)

    try:
        # Llamada al API externo
        url = f"https://api.apis.net.pe/v2/reniec/dni?numero={numero_dni}"
        headers = {
            "Authorization": "Bearer apis-token-13227.EZwhdL4nu5JksFBEwIxSl3D49lVEmwtP",
            "Accept": "application/json"
        }
        response = requests.get(url, headers=headers)

        # Si el API externo responde
        if response.status_code == 200:
            return JsonResponse(response.json())
        else:
            return JsonResponse({'error': 'Error al consultar el API externo'}, status=response.status_code)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)



""" Api IA """
class ChatbotView(APIView):
    def post(self, request):
        mensaje = request.data.get('mensaje') # O body['Body'] si viene de Twilio
        user_id = request.data.get('usuario', 'anonimo')

        # 1. Clasificar
        categoria = clasificar_intencion(mensaje)
        respuesta_final = ""

        # 2. Lógica según categoría
        if categoria == 'CONSULTA_GENERAL':
            # Usar RAG
            respuesta_final = consultar_rag(mensaje)
        elif categoria == 'SOPORTE':
            respuesta_final = "Hemos creado un ticket de soporte para ti. Un técnico te contactará."
            # Aquí podrías disparar una alerta a Slack/Email
        elif categoria == 'CITAS':
            respuesta_final = "Para agendar citas, por favor indica tu DNI (Lógica de citas aquí...)"
        else:
            respuesta_final = "No entendí tu solicitud, te paso con un humano."

        # 3. Guardar registro
        Ticket.objects.create(
            usuario=user_id,
            mensaje_original=mensaje,
            categoria=categoria,
            respuesta_bot=respuesta_final
        )

        return Response({
            "categoria_detectada": categoria,
            "respuesta": respuesta_final
        })

class ConversacionView(APIView):
    def post(self, request):
        mensaje = request.data.get('mensaje')
        usuario_id = request.data.get('usuario_id') # Ej: Número de WhatsApp

        if not mensaje or not usuario_id:
            return Response({"error": "Faltan datos"}, status=400)

        respuesta = procesar_mensaje_usuario(usuario_id, mensaje)

        return Response({
            "respuesta": respuesta
        })


 # --- TAREA EN SEGUNDO PLANO   WhatsApp API  ---
""" def tarea_procesar_ia(telefono, mensaje_usuario):
    
    Esta función corre en paralelo. Aquí es donde tu RAG puede 
    tardar 10 o 20 segundos sin romper WhatsApp.
    
    try:
        # 1. (Opcional) Enviar feedback de "Escribiendo..." o "Procesando"
        # enviar_mensaje_meta(telefono, "🔍 Analizando tu solicitud...")

        # 2. Tu lógica pesada de IA / Base de Datos
        respuesta_ia = procesar_mensaje_usuario(session_id=telefono, mensaje_usuario=mensaje_usuario)
        
        # 3. Enviar respuesta final
        enviar_mensaje_meta(telefono, respuesta_ia)
        
    except Exception as e:
        print(f"Error en hilo de IA: {e}")
        enviar_mensaje_meta(telefono, "Tuve un error interno procesando tu solicitud.") """

# --- WEBHOOK PRINCIPAL ---
""" @csrf_exempt
def meta_webhook(request):
    # 1. VERIFICACIÓN DEL WEBHOOK (Meta te saluda con GET)
    if request.method == 'GET':
        mode = request.GET.get('hub.mode')
        token = request.GET.get('hub.verify_token')
        challenge = request.GET.get('hub.challenge')

        if mode == 'subscribe' and token == settings.META_VERIFY_TOKEN:
            return HttpResponse(challenge, status=200)
        else:
            return HttpResponse("Token inválido", status=403)

    # 2. RECEPCIÓN DE MENSAJES (Meta envía datos con POST)
    if request.method == 'POST':
        try:
            body = json.loads(request.body.decode('utf-8'))
            
            # Navegar el JSON anidado de Meta
            entry = body.get('entry', [])[0]
            changes = entry.get('changes', [])[0]
            value = changes.get('value', {})
            messages = value.get('messages', [])

            if messages:
                mensaje_obj = messages[0]
                # Extraer datos clave
                telefono = mensaje_obj.get('from') # Ej: 51999888777
                msg_type = mensaje_obj.get('type')
                msg_id = mensaje_obj.get('id')
                
                # Marcar mensaje como recibido/leído en Meta
                marcar_como_leido(msg_id)

                if msg_type == 'text':
                    texto_usuario = mensaje_obj['text']['body']
                    
                    # AQUÍ ESTÁ LA CLAVE: No esperes a la IA.
                    # Lanza un hilo y devuelve 200 OK inmediatamente.
                    hilo = threading.Thread(
                        target=tarea_procesar_ia, 
                        args=(telefono, texto_usuario)
                    )
                    hilo.start()

            # Siempre devolver 200 OK rápido a Meta
            return HttpResponse("EVENT_RECEIVED", status=200)

        except Exception as e:
            print(f"Error en webhook: {e}")
            # Aun si falla tu lógica, devuelve 200 para que Meta no reintente
            return HttpResponse("ERROR", status=200) """

def tarea_procesar_ia(telefono, mensaje_usuario):
    print(f"🔄 Procesando mensaje de {telefono} en segundo plano...")
    # Aquí tu lógica de RAG / Clasificación
    respuesta = procesar_mensaje_usuario(telefono, mensaje_usuario)
    
    # Esto usará el "Modo Simulación" que definimos en utils.py
    enviar_mensaje_meta(telefono, respuesta)

@csrf_exempt
def meta_webhook(request):
    # GET para validación (Lo usará Meta cuando lo conectes)
    if request.method == 'GET':
        return HttpResponse(request.GET.get('hub.challenge', 'Token inválido'))

    # POST para recibir mensajes
    if request.method == 'POST':
        try:
            body = json.loads(request.body.decode('utf-8'))
            
            # --- PARSING ROBUSTO DE META ---
            # Navegamos la estructura oficial de WhatsApp
            entry = body.get('entry', [])
            if entry:
                changes = entry[0].get('changes', [])
                if changes:
                    value = changes[0].get('value', {})
                    messages = value.get('messages', [])
                    
                    if messages:
                        msg = messages[0]
                        telefono = msg.get('from')  # Tu ID simulado
                        texto = msg['text']['body'] # Tu mensaje

                        # Lanzamos el hilo (tu respuesta será inmediata 200 OK)
                        hilo = threading.Thread(
                            target=tarea_procesar_ia, 
                            args=(telefono, texto)
                        )
                        hilo.start()

            return HttpResponse("EVENT_RECEIVED", status=200)

        except Exception as e:
            print(f"Error parsing: {e}")
            return HttpResponse("ERROR", status=400)

VERIFY_TOKEN = "EAAR9gfWeAjYBQNBspJxr6S4qykJfWEDcZBEiZCt3NKTfsrtUhZCmf1dMpUmYZCr8muMyjuoFZCHZAEuRmZC3aqbO8vNZAjqVFO0um91rmnZBxt4E2IoAN3ZAT9K1hATJfZCJKb4GGUbfXVxSZAg5o0S6Mn6Q9fzhcUNsHKlUr48rUJ72NeAjkirnkhXdYqzSDbBZA0wEb5Gc1Xjlk0chjBt3A540NHSVCaEwbahZCgV7NX2Nls"   # Usa el mismo que pones en Meta

@csrf_exempt
def whatsapp_webhook(request):

    # -----------------------------------------------------
    # 1. VALIDACIÓN DEL VERIFY TOKEN (GET)
    # -----------------------------------------------------
    if request.method == "GET":
        mode = request.GET.get("hub.mode")
        challenge = request.GET.get("hub.challenge")
        token = request.GET.get("hub.verify_token")

        if mode == "subscribe" and token == VERIFY_TOKEN:
            return HttpResponse(challenge, status=200)
        else:
            return HttpResponse("Token inválido", status=403)

    # -----------------------------------------------------
    # 2. RECEPCIÓN DE MENSAJES (POST)
    # -----------------------------------------------------
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))

        # Asegurar que existe objeto entry
        if "entry" in data:
            entry = data["entry"][0]

            # Extraer cambios
            if "changes" in entry:
                changes = entry["changes"][0]
                value = changes.get("value", {})

                # IDENTIFICADORES (CRÍTICOS PARA TU SAAS)
                waba_id = value.get("metadata", {}).get("phone_number_id")
                display_phone = value.get("metadata", {}).get("display_phone_number")

                # Para rastrear cliente (ej: Topitop)
                print("WABA/Phone ID:", waba_id)
                print("Número visible:", display_phone)

                # Cuando llega un mensaje entrante
                if "messages" in value:
                    msg = value["messages"][0]

                    from_number = msg.get("from")        # Número del usuario
                    msg_type = msg.get("type")           # text, image, button, etc.
                    msg_id = msg.get("id")               # ID del mensaje de WhatsApp

                    # =====================================================
                    # PASO 1: CREAR O OBTENER EL CONTACTO
                    # =====================================================
                    contact, created = Contact.objects.get_or_create(
                        numero_celular=from_number,
                        defaults={
                            'nombre': 'Usuario',  # Nombre por defecto
                            'apellidos': f'WhatsApp {from_number}',
                            'estado_activo': True
                        }
                    )
                    
                    if created:
                        print(f"✓ Nuevo contacto creado: {contact.numero_celular}")
                    else:
                        print(f"✓ Contacto existente: {contact.numero_completo}")

                    # Procesar mensajes de texto
                    if msg_type == "text":
                        text = msg["text"]["body"]
                        print("Mensaje entrante:", text)

                        # =====================================================
                        # PASO 2: GUARDAR EL MENSAJE EN ContactMessage
                        # =====================================================
                        contact_msg = ContactMessage.objects.create(
                            contact=contact,
                            direccion="in",  # Mensaje entrante
                            mensaje=text,
                            provider_message_id=msg_id,
                            payload=msg,  # Guardar todo el payload de WhatsApp
                            sender=from_number
                        )
                        print(f"✓ Mensaje guardado: {contact_msg.id}")

                    # Procesar mensajes de botones
                    if msg_type == "interactive":
                        button_reply = msg["interactive"]["button_reply"]["title"]
                        print("Botón recibido:", button_reply)

                        # =====================================================
                        # PASO 2: GUARDAR EL MENSAJE DE BOTÓN EN ContactMessage
                        # =====================================================
                        contact_msg = ContactMessage.objects.create(
                            contact=contact,
                            direccion="in",  # Mensaje entrante
                            mensaje=f"Botón: {button_reply}",
                            provider_message_id=msg_id,
                            payload=msg,  # Guardar todo el payload de WhatsApp
                            sender=from_number
                        )
                        print(f"✓ Mensaje de botón guardado: {contact_msg.id}")

        return JsonResponse({"status": "ok"}, status=200)

    return HttpResponse("Método no permitido", status=405)