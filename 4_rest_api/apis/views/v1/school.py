from django.db.models import Count, OuterRef, Subquery
from django.db.models.functions import Coalesce

from apis.filters import SchoolFilter
from apis.models import Classroom, School, Student, Teacher
from apis.serializers import SchoolDetailSerializer, SchoolSerializer
from apis.views.v1.base import DetailSerializerViewSet


def count_per_school(model, school_path: str):
    """How many rows of `model` belong to the school, counted on their own
    table: joining all three would multiply each other's rows."""
    rows = (
        model.objects.filter(**{school_path: OuterRef("pk")})
        .order_by()
        .values(school_path)
        .annotate(count=Count("pk"))
        .values("count")
    )
    return Coalesce(Subquery(rows), 0)


class SchoolViewSet(DetailSerializerViewSet):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    detail_serializer_class = SchoolDetailSerializer
    filterset_class = SchoolFilter

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action != "retrieve":
            return queryset
        return queryset.annotate(
            classroom_count=count_per_school(Classroom, "school"),
            teacher_count=count_per_school(Teacher, "school"),
            student_count=count_per_school(Student, "classroom__school"),
        )
