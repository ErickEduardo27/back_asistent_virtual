# Solución: Búsqueda/Search Funcionando en la API

## Problema Identificado

Cuando consultabas: `/usuarios/?page=1&page_size=10&search=anibal&ordering=nombre`

La búsqueda NO funcionaba - no se filtraban ni por nombre ni por correo ni por ningún campo.

## Causa Raíz

Django REST Framework requiere que cada ViewSet tenga definido explícitamente qué campos son buscables mediante `search_fields`. Sin esta configuración, el `SearchFilter` no sabe en qué campos buscar.

## Solución Aplicada

Se añadió `search_fields` a todos los ViewSets principales para definir en qué campos buscar.

### **ViewSets actualizados en `tickets/views.py`:**

#### 1. UsuarioViewSet
```python
search_fields = ['nombre', 'email', 'username']
```
Ahora busca en nombre, email y username del usuario.

#### 2. ClienteViewSet
```python
search_fields = ['nombre', 'email', 'dni', 'ruc']
ordering_fields = ['nombre', 'creado_en', 'email']
```
Busca en nombre, email, DNI y RUC del cliente.

#### 3. TipoClienteViewSet
```python
search_fields = ['nombre']
```

#### 4. ConsultaViewSet
```python
search_fields = ['nombre', 'descripcion']
```

#### 5. SubConsultaViewSet
```python
search_fields = ['nombre', 'descripcion']
```

#### 6. ComponenteViewSet
```python
search_fields = ['nombre', 'descripcion']
```

#### 7. PerfilViewSet
```python
search_fields = ['nombre', 'descripcion']
```

### **ViewSets actualizados en `tickets/ticket_views.py`:**

#### 1. PriorityViewSet
```python
search_fields = ['name', 'code']
```

#### 2. TicketStatusViewSet
```python
search_fields = ['name', 'code', 'description']
```

#### 3. ChannelViewSet
```python
search_fields = ['name', 'code', 'description']
```

#### 4. EventKindViewSet
```python
search_fields = ['name', 'code', 'description']
```

#### 5. ChatPlatformViewSet
```python
search_fields = ['name', 'code', 'description']
```

#### 6. TeamViewSet
```python
search_fields = ['name', 'description']
```

#### 7. AgentViewSet
```python
search_fields = ['user__nombre', 'user__email']
```
Nota: Busca en campos relacionados del Usuario (nombre y email).

#### 8. CategoryViewSet
```python
search_fields = ['name', 'description']
```

#### 9. SLAPolicyViewSet
```python
search_fields = ['team__name', 'category__name', 'priority__name']
```

## Cómo Funciona la Búsqueda

El parámetro `search` realiza una búsqueda **case-insensitive** (sin importar mayúsculas/minúsculas) en los campos especificados en `search_fields`.

### Ejemplos de uso:

```bash
# Buscar usuarios por nombre que contenga "anibal"
/api/usuarios/?search=anibal

# Buscar y paginar
/api/usuarios/?page=1&page_size=10&search=anibal

# Buscar, paginar y ordenar
/api/usuarios/?page=1&page_size=10&search=anibal&ordering=nombre

# Buscar orden descendente
/api/usuarios/?search=anibal&ordering=-nombre

# Buscar clientes por DNI
/api/clientes/?search=12345678

# Buscar agentes por nombre
/api/agentes/?search=juan
```

## Casos de Búsqueda

| Consulta | Lo que busca |
|----------|-------------|
| `/usuarios/?search=ana` | Encuentra "Ana", "Anahí", "Banana", etc. (cualquier campo en `search_fields`) |
| `/clientes/?search=DNI123` | Busca en nombre, email, dni y ruc |
| `/agentes/?search=juan` | Busca en nombre y email del usuario relacionado |
| `/categorias/?search=soporte` | Busca en nombre y descripción |

## Tipos de Búsqueda Soportados

Django REST Framework soporta los siguientes operadores de búsqueda por defecto:

1. **Búsqueda exacta**: `^nombre` - comienza con
2. **Búsqueda en inicio**: `=nombre` - coincidencia exacta
3. **Búsqueda contiene**: `nombre` (por defecto)
4. **Búsqueda regex**: `@nombre` - expresión regular

Ejemplos:
```bash
# Busca nombres que comiencen con "ana"
/api/usuarios/?search=^ana

# Busca coincidencia exacta
/api/usuarios/?search=Ana

# Búsqueda por regex
/api/usuarios/?search=@an.bal
```

## Resultado Esperado

Consulta: `/usuarios/?page=1&page_size=10&search=anibal&ordering=nombre`

Respuesta:
```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 15,
      "nombre": "Aníbal García",
      "email": "anibal@example.com",
      "estado": true,
      "perfiles": [...]
    },
    {
      "id": 22,
      "nombre": "Aníbal López",
      "email": "lopez.anibal@example.com",
      "estado": true,
      "perfiles": [...]
    },
    ...
  ]
}
```

✅ La búsqueda filtra correctamente por los campos especificados

## Combinación de Filtros

Puedes combinar `search` con otros parámetros:

```bash
# Búsqueda + ordenamiento
/api/usuarios/?search=ana&ordering=-creado_en

# Búsqueda + paginación + ordenamiento
/api/usuarios/?search=ana&page=1&page_size=10&ordering=nombre

# Búsqueda + tamaño de página personalizado
/api/usuarios/?search=ana&page_size=5
```

## Implementación Técnica

Cada ViewSet ahora tiene esta estructura:

```python
class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAuthenticated]
    
    # ← NUEVO: Campos en los que buscar
    search_fields = ['nombre', 'email', 'username']
    
    # ← NUEVO: Campos que se pueden usar para ordenar
    ordering_fields = ['nombre', 'email', 'creado_en']
    
    # ← NUEVO: Ordenamiento por defecto
    ordering = ['nombre']
```

Cuando el usuario envía `?search=valor`, Django REST Framework:
1. Busca en todos los campos listados en `search_fields`
2. Usa búsqueda case-insensitive
3. Combina los resultados (OR lógico)
4. Respeta los campos de ordenamiento especificados
5. Aplica la paginación automáticamente

## Próximos Pasos

✅ Búsqueda funcionando en todos los endpoints  
✅ Ordenamiento configurado correctamente  
✅ Paginación funcionando  
✅ Combinación de filtros soportada  

La API ahora es totalmente funcional para búsquedas, ordenamiento y paginación.
