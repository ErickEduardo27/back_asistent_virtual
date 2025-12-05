from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class CustomPageNumberPagination(PageNumberPagination):
    """
    Clase de paginación personalizada que genera correctamente los URLs de próxima y anterior página
    """
    page_size = 10  # Tamaño de página por defecto
    page_size_query_param = 'page_size'  # Parámetro para cambiar el tamaño de página
    page_size_query_description = "Number of results to return per page."
    max_page_size = 100  # Máximo tamaño de página permitido
    
    def get_paginated_response(self, data):
        """
        Retorna la respuesta paginada con los campos: count, next, previous, results
        """
        return Response({
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })
