from apis.filters import ClassroomFilter
from apis.models import Classroom
from apis.serializers import ClassroomDetailSerializer, ClassroomSerializer
from apis.views.v1.base import DetailSerializerViewSet


class ClassroomViewSet(DetailSerializerViewSet):
    queryset = Classroom.objects.all()
    serializer_class = ClassroomSerializer
    detail_serializer_class = ClassroomDetailSerializer
    filterset_class = ClassroomFilter

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "retrieve":
            return queryset.prefetch_related("teachers", "students")
        return queryset
