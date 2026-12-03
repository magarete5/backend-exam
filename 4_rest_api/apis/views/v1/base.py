from rest_framework import viewsets


class DetailSerializerViewSet(viewsets.ModelViewSet):
    """
    Create, list, retrieve, update and delete, with a richer serializer for
    the detail than for the list and the write operations.
    """

    detail_serializer_class = None

    def get_serializer_class(self):
        if self.action == "retrieve" and self.detail_serializer_class:
            return self.detail_serializer_class
        return super().get_serializer_class()
