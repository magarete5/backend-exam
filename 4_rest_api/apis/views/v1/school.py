from django.db.models import Count

from apis.filters import SchoolFilter
from apis.models import School
from apis.serializers import SchoolDetailSerializer, SchoolSerializer
from apis.views.v1.base import DetailSerializerViewSet


class SchoolViewSet(DetailSerializerViewSet):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    detail_serializer_class = SchoolDetailSerializer
    filterset_class = SchoolFilter

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action != "retrieve":
            return queryset
        # The three joins multiply each other's rows, hence `distinct`. It
        # also counts a teacher of several classrooms of the school once.
        return queryset.annotate(
            classroom_count=Count("classrooms", distinct=True),
            teacher_count=Count("classrooms__teachers", distinct=True),
            student_count=Count("classrooms__students", distinct=True),
        )
