from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """Lists come in pages, so a large school does not return every row."""

    page_size = 20
    # A client may ask for more or fewer rows, within a limit.
    page_size_query_param = "page_size"
    max_page_size = 100
