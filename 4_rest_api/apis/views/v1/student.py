from apis.filters import StudentFilter
from apis.models import Student
from apis.serializers import StudentDetailSerializer, StudentSerializer
from apis.views.v1.base import DetailSerializerViewSet


class StudentViewSet(DetailSerializerViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    detail_serializer_class = StudentDetailSerializer
    filterset_class = StudentFilter

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "retrieve":
            return queryset.select_related("classroom")
        return queryset
