from django_filters import FilterSet, filters

from apis.models import Classroom, Gender, School, Student, Teacher


# The browsable API renders these as choices and prints each classroom with
# its school, so the school is fetched with it instead of once per row.
CLASSROOMS = Classroom.objects.select_related("school")


class SchoolFilter(FilterSet):
    name = filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = School
        fields = ["name"]


class ClassroomFilter(FilterSet):
    class Meta:
        model = Classroom
        fields = ["school"]


class PersonFilter(FilterSet):
    """Filters a teacher and a student share. Names match part of the name."""

    first_name = filters.CharFilter(lookup_expr="icontains")
    last_name = filters.CharFilter(lookup_expr="icontains")
    gender = filters.ChoiceFilter(choices=Gender.choices)


class TeacherFilter(PersonFilter):
    # A teacher reaches a school through several classrooms, so the join can
    # return the same teacher more than once: `distinct` removes the repeats.
    school = filters.ModelChoiceFilter(
        field_name="classrooms__school",
        queryset=School.objects.all(),
        distinct=True,
    )
    classroom = filters.ModelChoiceFilter(
        field_name="classrooms", queryset=CLASSROOMS
    )

    class Meta:
        model = Teacher
        fields = ["school", "classroom", "first_name", "last_name", "gender"]


class StudentFilter(PersonFilter):
    school = filters.ModelChoiceFilter(
        field_name="classroom__school", queryset=School.objects.all()
    )
    classroom = filters.ModelChoiceFilter(queryset=CLASSROOMS)

    class Meta:
        model = Student
        fields = ["school", "classroom", "first_name", "last_name", "gender"]
