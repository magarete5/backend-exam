from apis.filters import TeacherFilter
from apis.models import Teacher
from apis.serializers import TeacherDetailSerializer, TeacherSerializer
from apis.views.v1.base import DetailSerializerViewSet


class TeacherViewSet(DetailSerializerViewSet):
    # Every action prints the teacher's classrooms, as ids or in full.
    queryset = Teacher.objects.prefetch_related("classrooms")
    serializer_class = TeacherSerializer
    detail_serializer_class = TeacherDetailSerializer
    filterset_class = TeacherFilter
