# Solución: Paginación Correcta en la API

## Problema Identificado

Cuando consultabas: `/usuarios/?page=1&page_size=10&ordering=nombre`

Recibías una respuesta con:
```json
{
  "count": 13,
  "next": null,
  "previous": null,
  "results": [...]
}
```

El problema era que con **13 usuarios totales** y un `page_size=10`, debería haber un enlace `next` (para la página 2), pero aparecía como `null`.

## Causas Raíz

1. **Página por defecto demasiado grande (20)**: En `settings.py`, el `PAGE_SIZE` estaba configurado a 20, lo que conflictaba con tu `page_size=10`
2. **Falta de clase de paginación personalizada**: La configuración usaba la paginación por defecto de Django REST Framework, que a veces no genera correctamente las URLs de `next` y `previous`
3. **Falta de campos ordenables**: El `UsuarioViewSet` no tenía definidos los `ordering_fields`, lo que puede causar problemas con el parámetro `ordering`

## Solución Aplicada

### 1. Crear nueva clase de paginación personalizada

Se creó el archivo `tickets/pagination.py`:

```python
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

class CustomPageNumberPagination(PageNumberPagination):
    page_size = 10  # Tamaño de página por defecto
    page_size_query_param = 'page_size'  # Parámetro para cambiar tamaño
    page_size_query_description = "Number of results to return per page."
    max_page_size = 100  # Máximo tamaño permitido
    
    def get_paginated_response(self, data):
        """Retorna la respuesta paginada correctamente"""
        return Response({
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })
```

### 2. Actualizar `settings.py`

Cambios en `REST_FRAMEWORK`:
- `DEFAULT_PAGINATION_CLASS`: De `rest_framework.pagination.PageNumberPagination` a `tickets.pagination.CustomPageNumberPagination`
- `PAGE_SIZE`: De 20 a 10 (para coincidir con tu solicitud)

```python
REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'tickets.pagination.CustomPageNumberPagination',
    'PAGE_SIZE': 10,
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
}
```

### 3. Actualizar `UsuarioViewSet`

Se añadieron campos ordenables explícitos:

```python
class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAuthenticated]
    ordering_fields = ['nombre', 'email', 'creado_en']  # ← NUEVO
    ordering = ['nombre']  # ← NUEVO
    
    def get_serializer_class(self):
        if self.action == 'list':
            return UsuarioListSerializer
        elif self.action == 'create':
            return UsuarioCreateSerializer
        return UsuarioSerializer
```

## Resultado Esperado

Ahora cuando consultes: `/usuarios/?page=1&page_size=10&ordering=nombre`

Deberías recibir:
```json
{
  "count": 13,
  "next": "http://tuservidor/api/usuarios/?page=2&page_size=10&ordering=nombre",
  "previous": null,
  "results": [
    { "id": 9, "nombre": "...", "email": "...", ... },
    ...
  ]
}
```

## Beneficios Adicionales

✅ Paginación correcta en todos los endpoints  
✅ Soporte completo para el parámetro `page_size`  
✅ Soporte para ordenamiento por `nombre`, `email`, y `creado_en`  
✅ URLs de paginación bien formadas  
✅ Máximo de 100 resultados por página (seguridad)

## Cómo Probar

```bash
# Página 1 con 10 resultados
curl "http://localhost:8000/api/usuarios/?page=1&page_size=10&ordering=nombre"

# Página 2
curl "http://localhost:8000/api/usuarios/?page=2&page_size=10&ordering=nombre"

# Con tamaño diferente
curl "http://localhost:8000/api/usuarios/?page=1&page_size=5"

# Orden descendente
curl "http://localhost:8000/api/usuarios/?page=1&page_size=10&ordering=-nombre"
```
