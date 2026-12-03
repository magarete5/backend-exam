# บันทึกประกอบคำตอบ

## วิธีรัน

**ส่วนที่ 1: Logic Test**

```bash
python -m unittest discover -s 1_logic_test -v
```

**ส่วนที่ 4: REST API**

```bash
cd 4_rest_api
python -m venv .venv
.venv/Scripts/activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py test apis
python manage.py runserver
```

API อยู่ที่ `http://127.0.0.1:8000/api/v1/` ทุก endpoint ต้องเข้าสู่ระบบ ตาม `DEFAULT_PERMISSION_CLASSES` ที่โครงตั้งไว้ (Basic หรือ Session authentication) เปิดในเบราว์เซอร์แล้วเข้าสู่ระบบได้ที่ `http://127.0.0.1:8000/api-auth/login/`

ตัวอย่างด้วย curl (ใช้ชื่อและรหัสของ superuser ที่สร้างไว้):

```bash
curl -u admin:password -H "Content-Type: application/json" \
  -d '{"name": "North High School", "abbreviation": "NHS", "address": "1 North Road"}' \
  http://127.0.0.1:8000/api/v1/schools/
curl -u admin:password -H "Content-Type: application/json" \
  -d '{"school": 1, "grade": 1, "room": 2}' http://127.0.0.1:8000/api/v1/classrooms/
curl -u admin:password -H "Content-Type: application/json" \
  -d '{"first_name": "Anna", "last_name": "Smith", "gender": "female", "school": 1, "classrooms": [1]}' \
  http://127.0.0.1:8000/api/v1/teachers/
curl -u admin:password http://127.0.0.1:8000/api/v1/schools/1/
curl -u admin:password "http://127.0.0.1:8000/api/v1/teachers/?school=1&gender=female"
```

## Endpoint

| Resource | URL | ตัวกรองของรายการ |
| :--- | :--- | :--- |
| โรงเรียน | `/api/v1/schools/` | `name` |
| ห้องเรียน | `/api/v1/classrooms/` | `school` |
| ครู | `/api/v1/teachers/` | `school`, `classroom`, `first_name`, `last_name`, `gender` |
| นักเรียน | `/api/v1/students/` | `school`, `classroom`, `first_name`, `last_name`, `gender` |

ทุก resource รองรับ `POST` (สร้าง), `GET` รายการ, `GET /{id}/` (รายละเอียด), `PUT`/`PATCH` (แก้ไข) และ `DELETE`

รายการแบ่งหน้าละ 20 แถว (`?page=2`) เลือกขนาดได้ด้วย `?page_size=` สูงสุด 100 response ของรายการจึงอยู่ในรูป `{count, next, previous, results}`

หน้ารายละเอียดให้ข้อมูลเพิ่มจากรายการ

- โรงเรียน: `classroom_count`, `teacher_count`, `student_count`
- ห้องเรียน: `teachers`, `students`
- ครู: `classrooms` แบบเต็ม (`school` ยังเป็น id)
- นักเรียน: `classroom` แบบเต็ม

## การตัดสินใจที่โจทย์ไม่ได้ระบุ

**Logic Test**

- `find_tailing_zeroes` นับตัวประกอบ 5 แทนการคำนวณ factorial จึงรับเลขขนาดใหญ่ได้
- `find_max_index` คืน index แรกเมื่อค่ามากสุดซ้ำกัน
- `number_to_thai` อ่าน 0 ว่า "ศูนย์" และเลข 1 ท้ายจำนวนที่มีหลักอื่นว่า "เอ็ด" เช่น 1,000,001 คือ "หนึ่งล้านเอ็ด"
- `number_to_roman` รับเลขตัวเดียวตามตัวอย่างและ type ของฟังก์ชัน (คำอธิบายเขียนว่า list) เลข 0 คืน string ว่าง เพราะเลขโรมันไม่มีศูนย์

**REST API**

- ครูสังกัดโรงเรียนหนึ่งแห่ง (`school`) แม้ยังไม่มีห้อง จึงถูกนับในโรงเรียนและพบเมื่อกรองตามโรงเรียน ห้องที่ครูสอนต้องเป็นห้องของโรงเรียนนั้น ครูที่สอนหลายห้องถูกนับครั้งเดียว
- ห้องเรียนซ้ำ (ชั้นปีและทับเดียวกัน) ในโรงเรียนเดียวกันไม่ได้ ห้องที่ยังมีครูสอนย้ายไปโรงเรียนอื่นไม่ได้ เพราะครูจะสอนห้องนอกโรงเรียนของตัวเอง ส่วนนักเรียนย้ายตามห้องไป
- ลบห้องเรียนหรือโรงเรียนแล้ว นักเรียนไม่ถูกลบตาม แต่กลายเป็นยังไม่มีห้อง ส่วนครูถูกลบไปพร้อมโรงเรียนที่สังกัด
- เพศรับ `male`, `female`, `other`
- ตัวกรองชื่อค้นแบบบางส่วนและไม่สนตัวพิมพ์ ตัวกรองที่อ้าง id ที่ไม่มีอยู่ตอบ 400 ชื่อ parameter ใช้ `first_name` และ `last_name` ตามชื่อ field (โจทย์เขียนว่า firstname และ last name)
- ชั้นปีและทับเริ่มที่ 1
- serializer ของรายละเอียดแยกจากของรายการและการเขียน และ queryset ของรายละเอียดดึงข้อมูลที่เกี่ยวข้องมาในจำนวน query คงที่

## สิ่งที่แก้นอกจุดที่โจทย์ให้เติม

- `4_rest_api/exam_app/settings.py`: เพิ่ม `TEST_REQUEST_DEFAULT_FORMAT: 'json'` เพราะโครงรับเฉพาะ JSON และย้าย `JSONRenderer` ขึ้นก่อน `BrowsableAPIRenderer` เพื่อให้ client ที่ไม่ระบุ Accept ได้ JSON และได้ 204 เมื่อลบ
- `4_rest_api/exam_app/urls.py`: เพิ่ม `api-auth/` สำหรับเข้าสู่ระบบใน browsable API
- เพิ่ม `apis/pagination.py` และตั้ง `DEFAULT_PAGINATION_CLASS`
- เพิ่ม `apis/views/v1/classroom.py` และ `base.py` เพราะโครงไม่มีไฟล์ view ของห้องเรียน
- เพิ่ม `1_logic_test/test_logic.py`

## ข้อจำกัดที่ทราบ

- ทดสอบบน Python 3.13 ส่วน `.python-version` ของโจทย์ระบุ 3.10 โค้ดใช้ไวยากรณ์ที่ 3.10 รองรับ แต่ยังไม่ได้รันบน 3.10 จริง
