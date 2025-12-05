from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UsuarioViewSet, TipoClienteViewSet, ClienteViewSet, ConsultaViewSet, SubConsultaViewSet,
    ComponenteViewSet, PerfilViewSet, PerfilComponenteViewSet, PerfilUsuarioViewSet,
    RegisterView, LoginView, LogoutView, UserProfileView,
    UserComponentsView, UserProfilesView, consultar_dni
)
from .ticket_views import (
    PriorityViewSet, TicketStatusViewSet, ChannelViewSet, EventKindViewSet, ChatPlatformViewSet,
    TeamViewSet, AgentViewSet, CategoryViewSet, SLAPolicyViewSet,
    TicketViewSet, TicketParticipantViewSet, TicketEventViewSet, TicketCommentViewSet,
    TicketAttachmentViewSet, SatisfactionSurveyViewSet,
    ChatSessionViewSet, ChatMessageViewSet, TicketSourceLinkViewSet, HistorialTicketStatusViewSet,
    ContactViewSet, ContactMessageViewSet
)
from .dashboard_views import get_dashboard_tickets_totals_mes, get_dashboard_tiempo_resolucion, get_dashboard_tickets_mensuales_abiertos_cerrados, get_dashboard_tickets_semana_actual, get_dashboard_tickets_por_estado, get_dashboard_subconsultas_cantidad, get_dashboard_rendimiento_agentes
from .views import meta_webhook, whatsapp_webhook
# Create router and register viewsets
router = DefaultRouter()

# Viewsets originales (usuarios, perfiles, componentes)
router.register(r'usuarios', UsuarioViewSet)
router.register(r'tipos-cliente', TipoClienteViewSet)
router.register(r'clientes', ClienteViewSet)
router.register(r'consultas', ConsultaViewSet)
router.register(r'subconsultas', SubConsultaViewSet)
router.register(r'componentes', ComponenteViewSet)
router.register(r'perfiles', PerfilViewSet)
router.register(r'perfil-componentes', PerfilComponenteViewSet)
router.register(r'perfil-usuarios', PerfilUsuarioViewSet)

# Viewsets para catálogos
router.register(r'prioridades', PriorityViewSet)
router.register(r'estados-ticket', TicketStatusViewSet)
router.register(r'canales', ChannelViewSet)
router.register(r'tipos-evento', EventKindViewSet)
router.register(r'plataformas-chat', ChatPlatformViewSet)

# Viewsets para equipos y agentes
router.register(r'equipos', TeamViewSet)
router.register(r'agentes', AgentViewSet)

# Viewsets para categorías y SLA
router.register(r'categorias', CategoryViewSet)
router.register(r'politicas-sla', SLAPolicyViewSet)

# Viewsets para tickets
router.register(r'tickets', TicketViewSet)
router.register(r'participantes-ticket', TicketParticipantViewSet)
router.register(r'eventos-ticket', TicketEventViewSet)
router.register(r'comentarios-ticket', TicketCommentViewSet)
router.register(r'adjuntos-ticket', TicketAttachmentViewSet)
router.register(r'encuestas-satisfaccion', SatisfactionSurveyViewSet)

# Viewsets para chat
router.register(r'sesiones-chat', ChatSessionViewSet)
router.register(r'mensajes-chat', ChatMessageViewSet)
router.register(r'vinculos-ticket-origen', TicketSourceLinkViewSet)

# Viewsets para historial
router.register(r'historial-ticket-status', HistorialTicketStatusViewSet)

# Viewsets para contactos
router.register(r'contactos', ContactViewSet)
router.register(r'mensajes-contacto', ContactMessageViewSet)

urlpatterns = [
    # Endpoints de autenticación (sin autenticación requerida)
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    
    # Endpoints que requieren autenticación
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/profile/', UserProfileView.as_view(), name='user-profile'),
    path('auth/my-components/', UserComponentsView.as_view(), name='user-components'),
    path('auth/my-profiles/', UserProfilesView.as_view(), name='user-profiles'),
    path('api/consultar-dni/', consultar_dni, name='consultar_dni'),
    # API endpoints (requieren autenticación)
    path('api/', include(router.urls)),
    path('api/dashboard/tickets-totals-mes/', get_dashboard_tickets_totals_mes, name='dashboard-tickets-totals-mes'),
    path('api/dashboard/tiempo-resolucion/', get_dashboard_tiempo_resolucion, name='dashboard-tiempo-resolucion'),
    path('api/dashboard/tickets-mensuales-abiertos-cerrados/', get_dashboard_tickets_mensuales_abiertos_cerrados, name='dashboard-tickets-mensuales-abiertos-cerrados'),
    path('api/dashboard/tickets-semana-actual/', get_dashboard_tickets_semana_actual, name='dashboard-tickets-semana-actual'),
    path('api/dashboard/tickets-por-estado/', get_dashboard_tickets_por_estado, name='dashboard-tickets-por-estado'),
    path('api/dashboard/subconsultas-cantidad/', get_dashboard_subconsultas_cantidad, name='dashboard-subconsultas-cantidad'),
    path('api/dashboard/rendimiento-agentes/', get_dashboard_rendimiento_agentes, name='dashboard-rendimiento-agentes'),
    path('api/whatsapp_webhook/', meta_webhook, name='meta_webhook'),
    path('webhook/whatsapp/', whatsapp_webhook, name='whatsapp_webhook'),
]
