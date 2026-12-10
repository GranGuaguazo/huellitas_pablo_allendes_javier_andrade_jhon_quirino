"""
Paginación de los listados (DEFAULT_PAGINATION_CLASS de settings).

    GET /api/atenciones/?page=2               página 2, PAGE_SIZE resultados (settings)
    GET /api/atenciones/?page=2&page_size=5   el cliente elige el tamaño (máximo 100)

Respuesta: {"count", "next", "previous", "results"}. Una página que no
existe responde 404 con el formato de errores.py.
"""
from rest_framework.pagination import PageNumberPagination
from rest_framework.settings import api_settings


class Paginacion(PageNumberPagination):
    page_size_query_param = "page_size"
    max_page_size = 100


def paginar(request, view, elementos, serializer_class):
    """Pagina una lista de entidades y la serializa con `serializer_class`.

    Las vistas usan APIView (los casos de uso entregan listas, no querysets),
    por eso el paginador se llama aquí en vez de usar un ListAPIView.
    """
    paginador = api_settings.DEFAULT_PAGINATION_CLASS()
    pagina = paginador.paginate_queryset(elementos, request, view=view)
    return paginador.get_paginated_response(serializer_class(pagina, many=True).data)
