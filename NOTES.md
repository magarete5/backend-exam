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

API อยู่ที่ `http://127.0.0.1:8000/api/v1/` ทุก endpoint ต้องเข้าสู่ระบบ ตาม `DEFAULT_PERMISSION_CLASSES` ที่โครงตั้งไว้ (Basic หรือ Session authentication)

## Endpoint

| Resource | URL | ตัวกรองของรายการ |
| :--- | :--- | :--- |
| โรงเรียน | `/api/v1/schools/` | `name` |
| ห้องเรียน | `/api/v1/classrooms/` | `school` |
| ครู | `/api/v1/teachers/` | `school`, `classroom`, `first_name`, `last_name`, `gender` |
| นักเรียน | `/api/v1/students/` | `school`, `classroom`, `first_name`, `last_name`, `gender` |

ทุก resource รองรับ `POST` (สร้าง), `GET` รายการ, `GET /{id}/` (รายละเอียด), `PUT`/`PATCH` (แก้ไข) และ `DELETE`

หน้ารายละเอียดให้ข้อมูลเพิ่มจากรายการ

- โรงเรียน: `classroom_count`, `teacher_count`, `student_count`
- ห้องเรียน: `teachers`, `students`
- ครู: `classrooms` แบบเต็ม
- นักเรียน: `classroom` แบบเต็ม

## การตัดสินใจที่โจทย์ไม่ได้ระบุ

**Logic Test**

- `find_tailing_zeroes` นับตัวประกอบ 5 แทนการคำนวณ factorial จึงรับเลขขนาดใหญ่ได้
- `find_max_index` คืน index แรกเมื่อค่ามากสุดซ้ำกัน
- `number_to_thai` อ่าน 0 ว่า "ศูนย์" และเลข 1 ท้ายจำนวนที่มีหลักอื่นว่า "เอ็ด" เช่น 1,000,001 คือ "หนึ่งล้านเอ็ด"
- `number_to_roman` รับเลขตัวเดียวตามตัวอย่างและ type ของฟังก์ชัน (คำอธิบายเขียนว่า list) เลข 0 คืน string ว่าง เพราะเลขโรมันไม่มีศูนย์

**REST API**

- ครูไม่มีคอลัมน์โรงเรียนของตัวเอง โรงเรียนของครูได้จากห้องเรียนที่สอน ตามความสัมพันธ์ที่โจทย์ให้ ครูที่สอนหลายห้องในโรงเรียนเดียวกันจึงถูกนับและแสดงครั้งเดียว
- ห้องเรียนซ้ำ (ชั้นปีและทับเดียวกัน) ในโรงเรียนเดียวกันไม่ได้
- ลบห้องเรียนหรือโรงเรียนแล้ว นักเรียนไม่ถูกลบตาม แต่กลายเป็นยังไม่มีห้อง
- เพศรับ `male`, `female`, `other`
- ตัวกรองชื่อค้นแบบบางส่วนและไม่สนตัวพิมพ์ ตัวกรองที่อ้าง id ที่ไม่มีอยู่ตอบ 400
- serializer ของรายละเอียดแยกจากของรายการและการเขียน และ queryset ของรายละเอียดดึงข้อมูลที่เกี่ยวข้องมาในจำนวน query คงที่

## สิ่งที่แก้นอกจุดที่โจทย์ให้เติม

- `4_rest_api/exam_app/settings.py`: เพิ่ม `TEST_REQUEST_DEFAULT_FORMAT: 'json'` เพราะโครงรับเฉพาะ JSON
- เพิ่ม `apis/views/v1/classroom.py` และ `base.py` เพราะโครงไม่มีไฟล์ view ของห้องเรียน
- เพิ่ม `1_logic_test/test_logic.py`

## ข้อจำกัดที่ทราบ

- ทดสอบบน Python 3.13 ส่วน `.python-version` ของโจทย์ระบุ 3.10 โค้ดใช้ไวยากรณ์ที่ 3.10 รองรับ แต่ยังไม่ได้รันบน 3.10 จริง
- รายการยังไม่แบ่งหน้า (pagination) เพราะโจทย์และโครงไม่ได้กำหนด
