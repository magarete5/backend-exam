from rest_framework import serializers

from apis.models import Classroom, School, Student, Teacher

PERSON_FIELDS = ["id", "first_name", "last_name", "gender"]


class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ["id", "name", "abbreviation", "address"]


class SchoolDetailSerializer(SchoolSerializer):
    # Annotated by the view's queryset, so the detail costs one query.
    classroom_count = serializers.IntegerField(read_only=True)
    teacher_count = serializers.IntegerField(read_only=True)
    student_count = serializers.IntegerField(read_only=True)

    class Meta(SchoolSerializer.Meta):
        fields = [
            *SchoolSerializer.Meta.fields,
            "classroom_count",
            "teacher_count",
            "student_count",
        ]


class ClassroomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classroom
        fields = ["id", "school", "grade", "room"]

    def validate(self, attrs):
        # Its teachers would then teach a classroom of another school. Its
        # students simply move with it.
        school = attrs.get("school")
        moving = self.instance and school and school != self.instance.school
        if moving and self.instance.teachers.exists():
            raise serializers.ValidationError(
                {"school": "Move this classroom's teachers to another classroom first."}
            )
        return attrs


# The browsable API lists every classroom as a choice and prints each with
# its school, so the school is fetched with it instead of once per row.
CLASSROOM_CHOICES = Classroom.objects.select_related("school")


class TeacherSerializer(serializers.ModelSerializer):
    classrooms = serializers.PrimaryKeyRelatedField(
        many=True, required=False, queryset=CLASSROOM_CHOICES
    )

    class Meta:
        model = Teacher
        fields = [*PERSON_FIELDS, "school", "classrooms"]

    def validate(self, attrs):
        # On a partial update the field that is not sent keeps its value.
        school = attrs.get("school") or self.instance.school
        classrooms = attrs.get(
            "classrooms", self.instance.classrooms.all() if self.instance else []
        )
        if any(classroom.school_id != school.id for classroom in classrooms):
            raise serializers.ValidationError(
                {"classrooms": "A teacher can only teach classrooms of their own school."}
            )
        return attrs


class StudentSerializer(serializers.ModelSerializer):
    classroom = serializers.PrimaryKeyRelatedField(
        allow_null=True, required=False, queryset=CLASSROOM_CHOICES
    )

    class Meta:
        model = Student
        fields = [*PERSON_FIELDS, "classroom"]


class PersonSummarySerializer(serializers.Serializer):
    """A teacher or a student as listed inside a classroom."""

    id = serializers.IntegerField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    gender = serializers.CharField()


class ClassroomDetailSerializer(ClassroomSerializer):
    teachers = PersonSummarySerializer(many=True, read_only=True)
    students = PersonSummarySerializer(many=True, read_only=True)

    class Meta(ClassroomSerializer.Meta):
        fields = [*ClassroomSerializer.Meta.fields, "teachers", "students"]


class TeacherDetailSerializer(TeacherSerializer):
    classrooms = ClassroomSerializer(many=True, read_only=True)


class StudentDetailSerializer(StudentSerializer):
    classroom = ClassroomSerializer(read_only=True)
