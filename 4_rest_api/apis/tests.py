from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apis.models import Classroom, Gender, School, Student, Teacher


class ApiTestCase(APITestCase):
    """Two schools with classrooms, teachers and students, and a signed-in user."""

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("tester", password="x")

        cls.north = School.objects.create(
            name="North High School", abbreviation="NHS", address="1 North Road"
        )
        cls.south = School.objects.create(
            name="South Academy", abbreviation="SA", address="2 South Road"
        )

        cls.north_1_1 = Classroom.objects.create(school=cls.north, grade=1, room=1)
        cls.north_1_2 = Classroom.objects.create(school=cls.north, grade=1, room=2)
        cls.south_2_1 = Classroom.objects.create(school=cls.south, grade=2, room=1)

        # Anna teaches two classrooms of the north school, Boris one of them,
        # Dao the south one. Erin works at the north school, no classroom yet.
        cls.anna = Teacher.objects.create(
            first_name="Anna", last_name="Smith", gender=Gender.FEMALE,
            school=cls.north,
        )
        cls.anna.classrooms.set([cls.north_1_1, cls.north_1_2])
        cls.boris = Teacher.objects.create(
            first_name="Boris", last_name="Jones", gender=Gender.MALE,
            school=cls.north,
        )
        cls.boris.classrooms.set([cls.north_1_1])
        cls.dao = Teacher.objects.create(
            first_name="Dao", last_name="Kaew", gender=Gender.OTHER,
            school=cls.south,
        )
        cls.dao.classrooms.set([cls.south_2_1])
        cls.erin = Teacher.objects.create(
            first_name="Erin", last_name="Moss", gender=Gender.FEMALE,
            school=cls.north,
        )

        cls.chai = Student.objects.create(
            first_name="Chai", last_name="Smith", gender=Gender.MALE,
            classroom=cls.north_1_1,
        )
        cls.dara = Student.objects.create(
            first_name="Dara", last_name="Wong", gender=Gender.FEMALE,
            classroom=cls.north_1_1,
        )
        cls.ekk = Student.objects.create(
            first_name="Ekk", last_name="Jones", gender=Gender.MALE,
            classroom=cls.south_2_1,
        )

    def setUp(self):
        self.client.force_authenticate(self.user)

    def ids(self, url: str, **params) -> list[int]:
        response = self.client.get(url, params)
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        return [item["id"] for item in response.data["results"]]


class RenderingTest(ApiTestCase):
    def test_a_client_that_accepts_anything_gets_json(self):
        response = self.client.delete(
            f"/api/v1/students/{self.dara.id}/", HTTP_ACCEPT="*/*"
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_browsable_form_does_not_query_per_classroom(self):
        for room in range(3, 13):
            Classroom.objects.create(school=self.north, grade=1, room=room)

        # The row count of the page, the page, its classrooms, and one query
        # for every list of classroom choices with their school. The number
        # must not grow with the number of classrooms.
        with self.assertNumQueries(5):
            self.client.get("/api/v1/teachers/", HTTP_ACCEPT="text/html")


class PaginationTest(ApiTestCase):
    def test_lists_come_in_pages(self):
        for number in range(25):
            Student.objects.create(
                first_name=f"Student{number}",
                last_name="Page",
                gender=Gender.OTHER,
            )

        first = self.client.get("/api/v1/students/").data
        self.assertEqual(first["count"], 28)
        self.assertEqual(len(first["results"]), 20)
        self.assertIsNotNone(first["next"])

        second = self.client.get(first["next"]).data
        self.assertEqual(len(second["results"]), 8)
        self.assertIsNone(second["next"])

    def test_page_size_can_be_chosen_within_a_limit(self):
        response = self.client.get("/api/v1/students/", {"page_size": 2})
        self.assertEqual(len(response.data["results"]), 2)

        response = self.client.get("/api/v1/students/", {"page_size": 1000})
        self.assertEqual(len(response.data["results"]), 3)

    def test_filters_apply_before_paging(self):
        response = self.client.get("/api/v1/students/", {"gender": "female"})
        self.assertEqual(response.data["count"], 1)


class AuthenticationTest(ApiTestCase):
    def test_anonymous_requests_are_rejected(self):
        anonymous = APIClient()
        for resource in ["schools", "classrooms", "teachers", "students"]:
            response = anonymous.get(f"/api/v1/{resource}/")
            self.assertIn(
                response.status_code,
                [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN],
                resource,
            )


class SchoolApiTest(ApiTestCase):
    def test_create(self):
        payload = {"name": "West School", "abbreviation": "WS", "address": "3 West"}
        response = self.client.post("/api/v1/schools/", payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {"id": response.data["id"], **payload})
        self.assertTrue(School.objects.filter(name="West School").exists())

    def test_create_requires_every_field(self):
        response = self.client.post("/api/v1/schools/", {"name": "West School"})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(set(response.data), {"abbreviation", "address"})

    def test_list(self):
        self.assertEqual(self.ids("/api/v1/schools/"), [self.north.id, self.south.id])

    def test_list_filters_by_part_of_the_name(self):
        self.assertEqual(self.ids("/api/v1/schools/", name="north"), [self.north.id])
        self.assertEqual(self.ids("/api/v1/schools/", name="nowhere"), [])

    def test_detail_counts_classrooms_teachers_and_students(self):
        response = self.client.get(f"/api/v1/schools/{self.north.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "North High School")
        self.assertEqual(response.data["classroom_count"], 2)
        # Anna teaches two of its classrooms but is one teacher, and Erin
        # counts although she has no classroom yet.
        self.assertEqual(response.data["teacher_count"], 3)
        self.assertEqual(response.data["student_count"], 2)

    def test_detail_of_an_empty_school_counts_zero(self):
        empty = School.objects.create(name="Empty", abbreviation="E", address="-")
        response = self.client.get(f"/api/v1/schools/{empty.id}/")

        self.assertEqual(response.data["classroom_count"], 0)
        self.assertEqual(response.data["teacher_count"], 0)
        self.assertEqual(response.data["student_count"], 0)

    def test_detail_takes_one_query(self):
        with self.assertNumQueries(1):
            self.client.get(f"/api/v1/schools/{self.north.id}/")

    def test_update(self):
        response = self.client.patch(
            f"/api/v1/schools/{self.north.id}/", {"abbreviation": "NH"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.north.refresh_from_db()
        self.assertEqual(self.north.abbreviation, "NH")

    def test_delete_removes_its_classrooms_and_teachers_but_not_students(self):
        response = self.client.delete(f"/api/v1/schools/{self.south.id}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Classroom.objects.filter(school=self.south.id).exists())
        self.ekk.refresh_from_db()
        self.assertIsNone(self.ekk.classroom)
        self.assertFalse(Teacher.objects.filter(id=self.dao.id).exists())
        self.assertTrue(Teacher.objects.filter(id=self.boris.id).exists())

    def test_unknown_school_is_not_found(self):
        response = self.client.get("/api/v1/schools/999999/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class ClassroomApiTest(ApiTestCase):
    def test_create(self):
        payload = {"school": self.south.id, "grade": 3, "room": 4}
        response = self.client.post("/api/v1/classrooms/", payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {"id": response.data["id"], **payload})

    def test_a_school_cannot_have_the_same_classroom_twice(self):
        payload = {"school": self.north.id, "grade": 1, "room": 1}
        response = self.client.post("/api/v1/classrooms/", payload)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_grade_and_room_start_at_one(self):
        for grade, room in [(0, 1), (1, 0)]:
            payload = {"school": self.south.id, "grade": grade, "room": room}
            response = self.client.post("/api/v1/classrooms/", payload)

            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_two_schools_can_use_the_same_grade_and_room(self):
        payload = {"school": self.south.id, "grade": 1, "room": 1}
        response = self.client.post("/api/v1/classrooms/", payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_list_filters_by_school(self):
        self.assertEqual(
            self.ids("/api/v1/classrooms/", school=self.north.id),
            [self.north_1_1.id, self.north_1_2.id],
        )

    def test_filter_rejects_an_unknown_school(self):
        response = self.client.get("/api/v1/classrooms/", {"school": 999999})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_detail_lists_teachers_and_students(self):
        response = self.client.get(f"/api/v1/classrooms/{self.north_1_1.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [teacher["first_name"] for teacher in response.data["teachers"]],
            ["Anna", "Boris"],
        )
        self.assertEqual(
            response.data["students"][0],
            {
                "id": self.chai.id,
                "first_name": "Chai",
                "last_name": "Smith",
                "gender": "male",
            },
        )
        self.assertEqual(len(response.data["students"]), 2)

    def test_detail_does_not_query_per_person(self):
        # The classroom, its teachers and its students.
        with self.assertNumQueries(3):
            self.client.get(f"/api/v1/classrooms/{self.north_1_1.id}/")

    def test_update(self):
        response = self.client.patch(
            f"/api/v1/classrooms/{self.north_1_2.id}/", {"room": 5}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.north_1_2.refresh_from_db()
        self.assertEqual(self.north_1_2.room, 5)

    def test_a_classroom_with_teachers_cannot_change_school(self):
        url = f"/api/v1/classrooms/{self.north_1_2.id}/"

        response = self.client.patch(url, {"school": self.south.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("school", response.data)

        self.anna.classrooms.remove(self.north_1_2)
        response = self.client.patch(url, {"school": self.south.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_leaves_its_students_unassigned(self):
        response = self.client.delete(f"/api/v1/classrooms/{self.north_1_1.id}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.chai.refresh_from_db()
        self.assertIsNone(self.chai.classroom)
        self.assertEqual(list(self.anna.classrooms.all()), [self.north_1_2])


class TeacherApiTest(ApiTestCase):
    def test_create_in_several_classrooms(self):
        payload = {
            "first_name": "Fah",
            "last_name": "Lee",
            "gender": "female",
            "school": self.north.id,
            "classrooms": [self.north_1_1.id, self.north_1_2.id],
        }
        response = self.client.post("/api/v1/teachers/", payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        teacher = Teacher.objects.get(id=response.data["id"])
        self.assertEqual(teacher.classrooms.count(), 2)

    def test_create_requires_a_school(self):
        payload = {"first_name": "Fah", "last_name": "Lee", "gender": "female"}
        response = self.client.post("/api/v1/teachers/", payload)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("school", response.data)

    def test_classrooms_must_be_of_the_teachers_school(self):
        payload = {
            "first_name": "Fah",
            "last_name": "Lee",
            "gender": "female",
            "school": self.north.id,
            "classrooms": [self.north_1_1.id, self.south_2_1.id],
        }
        response = self.client.post("/api/v1/teachers/", payload)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("classrooms", response.data)

    def test_moving_school_needs_classrooms_of_the_new_school(self):
        url = f"/api/v1/teachers/{self.boris.id}/"

        response = self.client.patch(url, {"school": self.south.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.patch(
            url, {"school": self.south.id, "classrooms": [self.south_2_1.id]}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_without_a_classroom(self):
        payload = {
            "first_name": "Fah",
            "last_name": "Lee",
            "gender": "female",
            "school": self.south.id,
        }
        response = self.client.post("/api/v1/teachers/", payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["classrooms"], [])

    def test_create_rejects_an_unknown_gender(self):
        payload = {"first_name": "Fah", "last_name": "Lee", "gender": "unknown"}
        response = self.client.post("/api/v1/teachers/", payload)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("gender", response.data)

    def test_filter_by_school_includes_teachers_without_a_classroom(self):
        self.assertEqual(
            self.ids("/api/v1/teachers/", school=self.north.id),
            [self.anna.id, self.boris.id, self.erin.id],
        )
        self.assertEqual(
            self.ids("/api/v1/teachers/", school=self.south.id), [self.dao.id]
        )

    def test_filter_by_classroom(self):
        self.assertEqual(
            self.ids("/api/v1/teachers/", classroom=self.north_1_2.id),
            [self.anna.id],
        )

    def test_filter_by_names_and_gender(self):
        url = "/api/v1/teachers/"
        self.assertEqual(self.ids(url, first_name="ann"), [self.anna.id])
        self.assertEqual(self.ids(url, last_name="JONES"), [self.boris.id])
        self.assertEqual(self.ids(url, gender="male"), [self.boris.id])

    def test_filters_combine(self):
        self.assertEqual(
            self.ids("/api/v1/teachers/", school=self.north.id, gender="female"),
            [self.anna.id, self.erin.id],
        )

    def test_detail_lists_classrooms(self):
        response = self.client.get(f"/api/v1/teachers/{self.anna.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["school"], self.north.id)
        self.assertEqual(
            response.data["classrooms"],
            [
                {
                    "id": self.north_1_1.id,
                    "school": self.north.id,
                    "grade": 1,
                    "room": 1,
                },
                {
                    "id": self.north_1_2.id,
                    "school": self.north.id,
                    "grade": 1,
                    "room": 2,
                },
            ],
        )

    def test_update_replaces_the_classrooms(self):
        response = self.client.patch(
            f"/api/v1/teachers/{self.anna.id}/",
            {"classrooms": [self.north_1_2.id]},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(list(self.anna.classrooms.all()), [self.north_1_2])

    def test_delete(self):
        response = self.client.delete(f"/api/v1/teachers/{self.anna.id}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Teacher.objects.filter(id=self.anna.id).exists())
        self.assertTrue(Classroom.objects.filter(id=self.north_1_1.id).exists())


class StudentApiTest(ApiTestCase):
    def test_create(self):
        payload = {
            "first_name": "Gai",
            "last_name": "Lee",
            "gender": "other",
            "classroom": self.north_1_2.id,
        }
        response = self.client.post("/api/v1/students/", payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {"id": response.data["id"], **payload})

    def test_a_student_has_one_classroom(self):
        payload = {
            "first_name": "Gai",
            "last_name": "Lee",
            "gender": "male",
            "classroom": [self.north_1_1.id, self.north_1_2.id],
        }
        response = self.client.post("/api/v1/students/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("classroom", response.data)

    def test_filter_by_school(self):
        self.assertEqual(
            self.ids("/api/v1/students/", school=self.north.id),
            [self.chai.id, self.dara.id],
        )

    def test_filter_by_classroom(self):
        self.assertEqual(
            self.ids("/api/v1/students/", classroom=self.south_2_1.id),
            [self.ekk.id],
        )

    def test_filter_by_names_and_gender(self):
        url = "/api/v1/students/"
        self.assertEqual(self.ids(url, first_name="da"), [self.dara.id])
        self.assertEqual(self.ids(url, last_name="smith"), [self.chai.id])
        self.assertEqual(self.ids(url, gender="female"), [self.dara.id])

    def test_filter_rejects_an_unknown_gender(self):
        response = self.client.get("/api/v1/students/", {"gender": "unknown"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_detail_shows_the_classroom(self):
        response = self.client.get(f"/api/v1/students/{self.ekk.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["classroom"],
            {
                "id": self.south_2_1.id,
                "school": self.south.id,
                "grade": 2,
                "room": 1,
            },
        )

    def test_detail_takes_one_query(self):
        with self.assertNumQueries(1):
            self.client.get(f"/api/v1/students/{self.ekk.id}/")

    def test_update_moves_the_student_to_another_classroom(self):
        response = self.client.patch(
            f"/api/v1/students/{self.chai.id}/", {"classroom": self.north_1_2.id}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.chai.refresh_from_db()
        self.assertEqual(self.chai.classroom, self.north_1_2)

    def test_delete(self):
        response = self.client.delete(f"/api/v1/students/{self.dara.id}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Student.objects.filter(id=self.dara.id).exists())
