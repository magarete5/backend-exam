## Question
![](/assets/q_idempotency.png)
## Response Section

### ความหมาย

Idempotency คือคุณสมบัติที่ว่า **ส่งคำขอเดิมซ้ำกี่ครั้ง ผลต่อข้อมูลฝั่ง server ก็เท่ากับส่งครั้งเดียว**

เหตุผลที่ต้องสนใจเรื่องนี้คือเครือข่ายไว้ใจไม่ได้ สมมติ client ส่งคำขอจ่ายเงินแล้ว timeout client ไม่มีทางรู้เลยว่า server ยังไม่ได้รับคำขอ หรือทำงานเสร็จไปแล้วแต่คำตอบหายระหว่างทาง ทางเดียวที่ทำได้คือส่งซ้ำ ถ้า API ไม่เป็น idempotent ลูกค้าก็อาจโดนตัดเงินสองรอบ

### ใน REST แต่ละ method เป็นอย่างไร

| Method | Idempotent | เหตุผล |
| :--- | :---: | :--- |
| `GET` | ใช่ | อ่านอย่างเดียว |
| `PUT` | ใช่ | แทนที่ resource ทั้งก้อน ส่งซ้ำก็ได้ค่าเดิม |
| `DELETE` | ใช่ | ลบไปแล้ว ส่งซ้ำก็ยังถูกลบอยู่ (รอบสองอาจได้ 404 แต่ข้อมูลไม่ต่างจากเดิม) |
| `PATCH` | แล้วแต่เนื้อหา | `{"status": "paid"}` เป็น แต่ `{"increment": 1}` ไม่เป็น |
| `POST` | ไม่ | ส่งซ้ำมักได้ resource ใหม่ทุกครั้ง |

ข้อที่ควรระวังคือ HTTP แค่กำหนดข้อตกลงไว้ คนเขียนโค้ดต้องทำให้เป็นไปตามนั้นเอง ถ้า handler ของ `PUT` ไปบวกยอดสะสม มันก็ไม่เป็น idempotent อยู่ดี

### วิธีทำให้ `POST` เป็น idempotent

วิธีที่ใช้กันทั่วไปคือให้ client สร้างค่าสุ่มหนึ่งค่า (เช่น UUID) ต่อหนึ่งรายการที่ต้องการทำ แล้วส่งมาใน header `Idempotency-Key` ถ้าต้องส่งซ้ำก็ใช้ key เดิม ฝั่ง server ทำแบบนี้

1. เจอ key นี้ครั้งแรก ทำงานจริงแล้วบันทึก key คู่กับ response
2. เจอ key เดิมอีก ไม่ทำงานซ้ำ ส่ง response ที่บันทึกไว้กลับไป
3. key เดิมแต่เนื้อหาคำขอไม่เหมือนครั้งแรก ปฏิเสธ

### ตัวอย่างโค้ด (Django REST Framework)

```python
# models.py
from django.conf import settings
from django.db import models


class IdempotencyRecord(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    key = models.CharField(max_length=255)
    request_hash = models.CharField(max_length=64)
    response_status = models.PositiveSmallIntegerField()
    response_body = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # ตัวนี้คือสิ่งที่กันคำขอซ้ำที่เข้ามาพร้อมกัน
        constraints = [
            models.UniqueConstraint(
                fields=["user", "key"], name="unique_idempotency_key_per_user"
            )
        ]
```

```python
# views.py
import hashlib
import json

from django.db import IntegrityError, transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import IdempotencyRecord
from .serializers import PaymentSerializer


def hash_request(data) -> str:
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


class PaymentCreateView(APIView):
    def post(self, request):
        key = request.headers.get("Idempotency-Key")
        if not key:
            return Response(
                {"detail": "Idempotency-Key header is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = PaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request_hash = hash_request(request.data)

        try:
            # สร้าง payment และบันทึก key ใน transaction เดียวกัน
            # ถ้าอย่างใดอย่างหนึ่งพัง ทั้งคู่ถูก rollback
            with transaction.atomic():
                payment = serializer.save(user=request.user)
                body = PaymentSerializer(payment).data
                IdempotencyRecord.objects.create(
                    user=request.user,
                    key=key,
                    request_hash=request_hash,
                    response_status=status.HTTP_201_CREATED,
                    response_body=body,
                )
        except IntegrityError:
            record = IdempotencyRecord.objects.filter(
                user=request.user, key=key
            ).first()
            if record is None:
                raise  # ไม่ได้ชนเพราะ key ซ้ำ ปล่อยให้เป็น error ตามปกติ
            if record.request_hash != request_hash:
                return Response(
                    {"detail": "This Idempotency-Key was used with a different request."},
                    status=status.HTTP_422_UNPROCESSABLE_ENTITY,
                )
            # key นี้เคยทำสำเร็จแล้ว คืนผลเดิม ไม่สร้าง payment ซ้ำ
            return Response(record.response_body, status=record.response_status)

        return Response(body, status=status.HTTP_201_CREATED)
```

ฝั่ง client ใช้ key เดียวตลอดการลองใหม่

```python
import uuid

import requests

key = str(uuid.uuid4())  # หนึ่ง key ต่อหนึ่งรายการ ไม่ใช่ต่อหนึ่งครั้งที่ส่ง

for attempt in range(3):
    try:
        response = requests.post(
            "https://api.example.com/payments/",
            json={"order_id": 42, "amount": "100.00"},
            headers={"Idempotency-Key": key},
            timeout=5,
        )
        break
    except requests.Timeout:
        continue  # ส่งซ้ำด้วย key เดิมได้
```

### จุดที่ผมคิดว่าพลาดง่าย

- **เช็คก่อนแล้วค่อยสร้างไม่พอ** ถ้าเขียนแบบ `if not exists: create` สองคำขอที่มาพร้อมกันผ่านการเช็คได้ทั้งคู่ ต้องให้ unique constraint ของฐานข้อมูลเป็นตัวตัดสิน
- **บันทึก key ต้องอยู่ใน transaction เดียวกับงานจริง** ไม่อย่างนั้นถ้าระบบล่มระหว่างสองขั้น งานจะสำเร็จโดยไม่มี key บันทึกไว้ แล้วการส่งซ้ำจะทำงานซ้ำ
- **ถ้ามีการเรียกระบบภายนอก** เช่น payment gateway ควรส่ง key ต่อไปให้ระบบนั้นด้วย เพราะ transaction ของเรา rollback ฝั่งเขาไม่ได้
- **key ควรมีอายุ** เช่น 24 ชั่วโมง แล้วลบทิ้ง ไม่อย่างนั้นตารางจะโตไปเรื่อย ๆ

นอกจากใช้ key แล้ว บางกรณีออกแบบให้เป็น idempotent ตั้งแต่ต้นได้ เช่น ใช้ `PUT /orders/{uuid}` โดยให้ client กำหนด id เอง หรือเขียนคำสั่งแบบกำหนดค่าปลายทาง (`SET status = 'paid'`) แทนแบบบวกลบจากค่าเดิม
