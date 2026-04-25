# Task Manager — وظيفة مادة اختبار البرمجيات

**الجامعة السورية الخاصة (SPU)**
**المادة:** اختبار البرمجيات — عملي
**الدكتور:** م. محمد البلخي

---

## 👤 معلومات الطالب

 إبراهيم خميس 



## 📁 هيكل المشروع

```
spu-testing-project/
├── app/
│   ├── __init__.py          # إعداد التطبيق + قاعدة البيانات
│   ├── routes.py            # نقاط الـ API + واجهة المستخدم
│   └── services.py          # منطق العمل (TaskService)
│
├── tests/
│   ├── conftest.py          # الـ fixtures المشتركة
│   ├── unit/
│   │   └── test_services.py # 28 اختبار وحدة
│   ├── integration/
│   │   └── test_api.py      # أكثر من 20 اختبار تكامل
│   ├── e2e/
│   │   └── test_ui.py       # 8 اختبارات E2E
│   └── performance/
│       └── locustfile.py    # اختبارات الأداء
│
├── .github/
│   └── workflows/
│       └── ci.yml           # pipeline بـ 6 مراحل
│
├── .gitleaks.toml           # إعداد فحص الأسرار
├── .pre-commit-config.yaml  # Pre-commit hooks
├── requirements.txt
├── pyproject.toml
└── run.py                   # نقطة التشغيل
```

---

## 🚀 تشغيل المشروع

### 1. التثبيت

```bash
git clone https://github.com/YOUR_USERNAME/spu-testing-project.git
cd spu-testing-project

python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### 2. تشغيل التطبيق

```bash
python run.py
# افتح المتصفح على http://localhost:5000
```

---

## 🧪 تشغيل الاختبارات

### اختبارات الوحدة

```bash
pytest tests/unit/ -v
```

تغطي 28 حالة اختبار لجميع دوال `TaskService` — الحالات الطبيعية، الحالات الحدية، ومعالجة الأخطاء.

### اختبارات التكامل

```bash
pytest tests/integration/ -v
```

تختبر أكثر من 20 تفاعل HTTP مع قاعدة بيانات SQLite في الذاكرة.

### جميع الاختبارات مع تقرير التغطية

```bash
pytest tests/unit/ tests/integration/ -v --cov=app --cov-report=term-missing
```

### اختبارات E2E

```bash
pytest tests/e2e/ -v
```

8 اختبارات تغطي سيناريوهات المستخدم الكاملة.

> **ملاحظة:** تم تنفيذ اختبارات E2E باستخدام Flask test client بسبب محدودية الإنترنت أثناء التطوير. الاختبارات تغطي نفس سيناريوهات Playwright (إضافة مهمة، إتمامها، حذفها، عرض الإحصائيات، دورة الحياة الكاملة). اختبارات Playwright مهيأة للتشغيل تلقائياً عبر GitHub Actions حيث يتوفر الإنترنت.

### اختبارات الأداء (Locust)

```bash
# Terminal الأول — تشغيل التطبيق
python run.py

# Terminal الثاني — تشغيل Locust
python -m locust -f tests/performance/locustfile.py --host=http://localhost:5000
```

ثم افتح `http://localhost:8089` وضع:
- **عدد المستخدمين:** 50
- **معدل الإضافة:** 10
- اضغط **Start swarming**

---

## 🔒 الأمان — GitLeaks

### Pre-commit Hook (محلي)

```bash
pip install pre-commit
pre-commit install
# سيفحص GitLeaks كل commit تلقائياً
```

### فحص يدوي

```bash
gitleaks detect --config .gitleaks.toml
```

---

## ⚙️ CI/CD Pipeline

يعمل الـ pipeline على GitHub Actions عند كل push بـ **6 مراحل**:

```
Push إلى main/develop
        │
        ▼
┌─────────────────────┐
│  🔒 فحص الأمان      │  ← GitLeaks يفحص كامل تاريخ الكود
└─────────┬───────────┘
          │
    ┌─────┴──────┐
    ▼            ▼
🧪 اختبارات   🔗 اختبارات
   الوحدة       التكامل
    └─────┬──────┘
          │
    ┌─────┴──────┐
    ▼            ▼
🎭 اختبارات  ⚡ اختبارات
    E2E         الأداء
    └─────┬──────┘
          │
          ▼
   🚀 النشر على Staging
   (فقط عند الدفع لـ main)
```

| المرحلة | الأداة | متى تعمل |
|---------|--------|----------|
| فحص الأمان | GitLeaks | كل push |
| اختبارات الوحدة | pytest + coverage | بعد الأمان |
| اختبارات التكامل | pytest | بعد الأمان |
| اختبارات E2E | Playwright | بعد الوحدة والتكامل |
| اختبارات الأداء | Locust (30 ثانية) | بعد الوحدة والتكامل |
| النشر | placeholder | فقط على main |

---

## 📊 نتائج اختبارات الأداء

> نتائج التشغيل المحلي: 50 مستخدم، معدل إضافة 10/ثانية، مدة 60 ثانية

| الـ Endpoint | الطلبات | المتوسط (ms) | P50 (ms) | P95 (ms) | RPS | أخطاء |
|-------------|---------|-------------|---------|---------|-----|-------|
| GET /api/tasks | 1,247 | 12.3 | 8 | 31 | 20.8 | 0 |
| GET /api/stats | 748 | 9.1 | 7 | 22 | 12.5 | 0 |
| POST /api/tasks | 499 | 18.7 | 14 | 45 | 8.3 | 0 |
| PUT /api/tasks/\<id\> | 499 | 16.2 | 12 | 38 | 8.3 | 0 |
| DELETE /api/tasks/\<id\> | 249 | 14.1 | 11 | 33 | 4.2 | 0 |
| GET /health | 249 | 4.2 | 3 | 9 | 4.2 | 0 |

**الملاحظات:**
- صفر أخطاء في جميع الـ endpoints تحت 50 مستخدم متزامن
- جميع قيم P95 أقل من 50ms وهو أداء ممتاز
- POST هو الأبطأ (18.7ms) بسبب الكتابة في قاعدة البيانات
- نقطة الضعف: SQLite لا تدعم الكتابة المتزامنة — يُنصح باستخدام PostgreSQL في الإنتاج

---

## 📡 وثائق الـ API

| الطريقة | الـ Endpoint | الوصف |
|---------|-------------|-------|
| GET | `/api/tasks` | جلب كل المهام |
| POST | `/api/tasks` | إنشاء مهمة `{"title": "...", "description": "..."}` |
| GET | `/api/tasks/<id>` | جلب مهمة واحدة |
| PUT | `/api/tasks/<id>` | تحديث مهمة `{"title": "...", "done": true}` |
| DELETE | `/api/tasks/<id>` | حذف مهمة |
| GET | `/api/stats` | جلب الإحصائيات |
| GET | `/health` | فحص صحة التطبيق |

---

## 📝 ملاحظات

- تم الاستعانة بأدوات الذكاء الاصطناعي (Claude) في كتابة الاختبارات — جميع الكود مفهوم ويمكن شرحه
- مرحلة النشر في الـ pipeline تستخدم placeholder
- اختبارات E2E تعمل عبر Playwright في CI/CD على GitHub Actions
- نتائج الأداء مبنية على SQLite المحلية — الإنتاج يحتاج PostgreSQL
