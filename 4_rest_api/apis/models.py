from django.core.validators import MinValueValidator
from django.db import models


class Gender(models.TextChoices):
    MALE = "male", "Male"
    FEMALE = "female", "Female"
    OTHER = "other", "Other"


class School(models.Model):
    name = models.CharField(max_length=255)
    abbreviation = models.CharField(max_length=50)
    address = models.TextField()

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return self.name


class Classroom(models.Model):
    """A room of a school, e.g. grade 1 room 2, written 1/2."""

    school = models.ForeignKey(
        School, on_delete=models.CASCADE, related_name="classrooms"
    )
    # Grades and rooms are counted from 1: there is no grade 0 or room 0/0.
    grade = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    # The number after the slash ("ทับ").
    room = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ["school_id", "grade", "room"]
        constraints = [
            models.UniqueConstraint(
                fields=["school", "grade", "room"],
                name="unique_classroom_per_school",
            )
        ]

    def __str__(self) -> str:
        return f"{self.school.abbreviation} {self.grade}/{self.room}"


class Person(models.Model):
    """What a teacher and a student have in common."""

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=Gender.choices)

    class Meta:
        abstract = True
        ordering = ["id"]

    def __str__(self) -> str:
        return f"{self.first_name} {self.last_name}"


class Teacher(Person):
    # A teacher works at one school, also before being given a classroom.
    school = models.ForeignKey(
        School, on_delete=models.CASCADE, related_name="teachers"
    )
    # A teacher teaches in many classrooms of that school, and a classroom
    # has many teachers.
    classrooms = models.ManyToManyField(
        Classroom, related_name="teachers", blank=True
    )


class Student(Person):
    # A student belongs to one classroom. Removing the classroom leaves the
    # student unassigned instead of deleting the student with it.
    classroom = models.ForeignKey(
        Classroom,
        on_delete=models.SET_NULL,
        related_name="students",
        null=True,
        blank=True,
    )
