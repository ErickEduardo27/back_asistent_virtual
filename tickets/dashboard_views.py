


from django.db import connection
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view

@api_view(['GET'])
def get_dashboard_tickets_totals_mes(request):
    """Obtener totales de tickets del mes actual y anterior"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM fn_tickets_total_mes();")
        result = cursor.fetchone()

    data = {
        "total_mes": result[0],
        "total_mes_anterior": result[1],
        "variacion_percent": result[2],
    }
    return Response(data, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_dashboard_tiempo_resolucion(request):
    """Obtener tiempo de resolución promedio"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM fn_tiempo_resolucion();")
        result = cursor.fetchone()

    data = {
        "tiempo_prom_resolucion": result[0],
        "variacion_porcentual": result[1],
        "tendencia": result[2],
    }
    return Response(data, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_dashboard_tickets_mensuales_abiertos_cerrados(request):
    """Obtener datos de tickets abiertos y cerrados para TODOS los meses del año - Formato para gráficos"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM fn_tickets_mensuales_abiertos_cerrados();")
        results = cursor.fetchall()

    # Extraer datos en arrays separados
    meses = []
    data_abiertos = []
    data_cerrados = []
    
    for row in results:
        meses.append(row[0])  # mes_nombre
        data_abiertos.append(row[2])  # tickets_abiertos
        data_cerrados.append(row[3])  # tickets_cerrados
    
    data = {
        "meses": meses,
        "data_abiertos": data_abiertos,
        "data_cerrados": data_cerrados
    }
    return Response(data, status=status.HTTP_200_OK)

@api_view(['GET'])
def get_dashboard_tickets_semana_actual(request):
    """Obtener datos de tickets creados en la semana actual - Formato para gráficos"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM fn_tickets_semana_actual();")
        results = cursor.fetchall()

    # Extraer datos en arrays separados
    dias = []
    data_tickets = []
    
    for row in results:
        dias.append(row[0])  # dia_nombre
        data_tickets.append(row[2])  # tickets_creados
    
    data = {
        "dias": dias,
        "data_tickets": data_tickets
    }
    return Response(data, status=status.HTTP_200_OK)

@api_view(['GET'])
def get_dashboard_tickets_por_estado(request):
    """Obtener estadísticas de tickets por estado - Formato para gráficos"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM fn_tickets_por_estado();")
        results = cursor.fetchall()

    data = [
        {
            "estados": row[0],
            "cantidad_actual": row[1],
            "cantidad_anterior": row[2],
            "variacion_porcentual": row[3]
        }
        for row in results  # ✅ Ahora itera sobre todos los resultados
    ]
    return Response(data, status=status.HTTP_200_OK)
    

@api_view(['GET'])
def get_dashboard_subconsultas_cantidad(request):
    """Obtener cantidad de tickets por subconsulta (todas las subconsultas)"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM fn_subconsultas_cantidad();")
        results = cursor.fetchall()  # ✅ Cambié de fetchone() a fetchall()

    data = [
        {
            "consulta_nombre": row[0],
            "subconsulta_nombre": row[1],
            "cantidad_tickets": row[2],
            "porcentaje": row[3],
            "tiempo_promedio_resolucion": row[4],
        }
        for row in results  # ✅ Ahora itera sobre todos los resultados
    ]
    return Response(data, status=status.HTTP_200_OK)

@api_view(['GET'])
def get_dashboard_rendimiento_agentes(request):
    """Obtener rendimiento de todos los agentes"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM fn_rendimiento_agentes();")
        results = cursor.fetchall()  # ✅ Cambié de fetchone() a fetchall()

    data = [
        {
            "agente": row[0],
            "tickets_pendientes": row[1],
            "tickets_resueltos": row[2],
            "tiempo_promedio_resolucion": row[3]
        }
        for row in results  # ✅ Ahora itera sobre todos los resultados
    ]
    return Response(data, status=status.HTTP_200_OK)