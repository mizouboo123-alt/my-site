# 🚀 كيفاش تنشر الموقع وتاخد رابط عمومي

الموقع واجد للنشر. الملفات اللي خاصك ترفع هي:

```
app.py            ← الموقع كامل
bg.gif            ← الخلفية
requirements.txt  ← المكتبات (Flask + gunicorn)
Procfile          ← أمر التشغيل
Dockerfile        ← اختياري (غير لـ Hugging Face)
.gitignore        ← اختياري
```

> ⚠️ ما ترفعش `messages.txt` — فيه رسائل الناس.

---

## الخيار 1 (الأحسن): Render — رابط مثل `https://my-site.onrender.com`

مجاني، بلا كارت بنكي، ولكن خاصك حساب GitHub.

### أ) حط الكود فـ GitHub
1. سير لـ <https://github.com> وسجل حساب (مجاني).
2. كليكي على **+** فوق على اليمين ← **New repository**.
3. سميه `my-site`، خليه **Public**، وكليكي **Create repository**.
4. فالصفحة الجديدة كليكي **uploading an existing file**.
5. جرّ الملفات: `app.py`, `bot.py`, `bg.jpg`, `requirements.txt`, `Procfile` (و `.gitignore` إلا بغيت).
6. تحت كليكي **Commit changes**.

### ب) ربط Render
1. سير لـ <https://render.com> ← **Get Started** ← سجل بـ **GitHub**.
2. **New +** ← **Web Service** ← اختار الريبو `my-site` ← **Connect**.
3. عمّر بحال هكذا:
   - **Language**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`
   - **Instance Type**: `Free`
4. فـ **Environment Variables** زيد:
   - `SECRET_KEY` = كلمة سر طويلة عشوائية (ما تكتبهاش فالكود — خليها `********` فالمشروع)
   - `DISCORD_WEBHOOK` = رابط الـ Webhook (سري، غير فـ Environment)
   - `TEST_DISCORD_KEY` = (اختياري) مفتاح باش تحمي صفحة `/test-discord`
   - `VAULT_CODE` = (اختياري) كلمة الباب المخفي `/vault`. الافتراضية فالكود، بدّلها إلا بغيتي.
5. كليكي **Create Web Service** واستنى 2-3 دقايق.
6. الرابط ديالك كيبان فوق: `https://my-site-xxxx.onrender.com` ✅

> ملاحظة: فالخطة المجانية الموقع كيرقد بعد 15 دقيقة بلا زيارة. أول زيارة من بعد كتاخد ~30 ثانية باش يفيق. عادي.

---

## 🤖 بوت ديسكورد: أمر `/dm` + ترحيب فالخاص

البوت كيتشغل مع نفس خدمة Render (فـ thread)، وكيتفعل غير إلا حطيت `DISCORD_BOT_TOKEN`.

### 1) خلق البوت
1. سير لـ <https://discord.com/developers/applications> ← **New Application** ← سميه `GHOSTS`.
2. من اليسار: **Bot** ← **Reset Token** ← **Copy** (هاد التوكن سري، ما تشاركوش).
3. فـ نفس الصفحة، تحت **Privileged Gateway Intents**، فعّل **SERVER MEMBERS INTENT** (ضروري باش البوت يعرف ملي كيدخل عضو جديد).
4. من اليسار: **OAuth2** ← **URL Generator**:
   - **Scopes**: `bot` + `applications.commands`
   - **Bot Permissions**: `View Channels` + `Send Messages` (كافيين)
5. حل الرابط اللي تخلق ودخل البوت للسيرفر ديالك.

### 2) ضبط Render
فـ **Environment Variables** زيد:
- `DISCORD_BOT_TOKEN` = التوكن ديال البوت
- `GUILD_ID` = ID ديال السيرفر (كليك يمين على السيرفر ← **Copy Server ID**، خاصك تفعّل Developer Mode)
- `DM_ALLOWED_IDS` = (اختياري) IDs مسموح ليهم يستعملو `/dm`، مفصولة بفاصلة. الافتراضي هو الاونر.
- `RUN_DISCORD_BOT` = `1` (خليها `0` إلا بغيتي توقف البوت)

من بعد **Manual Deploy** ← **Deploy latest commit**. فـ **Logs** خاصك تشوف:
```
[bot] logged in as GHOSTS#.... (ID)
```

### 3) الاستعمال
- فالسيرفر كتب `/dm` ← اختار الشخص ← كتب الرسالة. غير اللي مسموح ليه يقدر يستعملها.
- ملي كيدخل عضو جديد للسيرفر، كيوصلو فالخاص:
  **«👻 مرحبا بيك فسيرفر GHOSTS»** + الموقع + تلميح على الباب المخفي.

> ⚠️ مهم: فالخطة المجانية ديال Render، الموقع كيرقد بعد 15 دقيقة بلا HTTP. ملي كيرقد، البوت كيقطع وحتى ترحيب الأعضاء الجدد ما كيوصلش. هاد المشروع فيه **self keep-alive** كيضرب `/healthz` من داخل السيرفر كل 10 دقايق (كينطلق أوتوماتيكيا ملي `RENDER=true`). باش تكون مضمون 100%، زيد **Uptime Monitor** خارجي مجاني (مثلا <https://cron-job.org> ولا UptimeRobot) كيضرب `https://my-site-iz0h.onrender.com/healthz` كل 5 دقايق.

---

## الخيار 2: PythonAnywhere — بلا GitHub وبلا Docker

مجاني، بلا كارت، والرابط كيكون `https://USERNAME.pythonanywhere.com`.

1. سجل فـ <https://www.pythonanywhere.com> (Beginner account = مجاني).
2. **Files** ← **Upload a file** ← رفع `app.py` و `bot.py` و `bg.jpg`.
3. **Consoles** ← **Bash** ← كتب:
   ```bash
   pip install --user flask
   ```
4. **Web** ← **Add a new web app** ← **Next** ← **Manual configuration** ← **Python 3.10** ← **Next**.
5. فـ نفس الصفحة، دخل لـ **WSGI configuration file** (رابط أزرق فوق) وبدل كلشي بـ:
   ```python
   import sys
   path = '/home/USERNAME'
   if path not in sys.path:
       sys.path.insert(0, path)
   from app import app as application
   ```
   (بدل `USERNAME` باسم المستخدم ديالك)
6. **Save** ← رجع لـ **Web** ← كليكي الزر الأخضر **Reload**.
7. الرابط: `https://USERNAME.pythonanywhere.com` ✅

> ملاحظة: فالحساب المجاني خاصك كليكي على زر تجديد "Run until 3 months" كل 3 شهور.

---

## الخيار 3: Hugging Face Spaces — رفع ملفات فقط، بلا GitHub

الرابط كيكون `https://USERNAME-SPACENAME.hf.space`.

1. سجل فـ <https://huggingface.co>.
2. **New Space** ← **Docker** ← **Blank** ← سميه `my-site` ← **Create Space**.
3. فـ **Files** ← **Add file** ← رفع `app.py`, `bg.gif`, `requirements.txt`, `Dockerfile`.
4. بدل `README.md` ديال الـ Space وحط فيه:
   ```markdown
   ---
   title: My Site
   sdk: docker
   app_port: 7860
   ---
   ```
5. استنى يتبنى (Build) وشوف الرابط فـ **Embed this Space**: `https://USERNAME-my-site.hf.space` ✅

> ملاحظة: الـ Space كيرقد بعد مدة بلا زيارة، وأول زيارة كتاخد وقت.

---

## بعد النشر — شوف واش كلشي يخدم

- `https://الرابط ديالك/` ← الصفحة الرئيسية
- `https://الرابط ديالك/services` ← الخدمات
- `https://الرابط ديالك/contact` ← الفورم (الرسائل كتوصل لديسكورد)
- `https://الرابط ديالك/test-discord` ← تجربة الديسكورد

من بعد ما يخدم، تقدر تسجل الموقع فـ **Google Search Console** باش يتبان فالبحث ديال جوجل.

---

## 🛡️ الحماية اللي مضافة فالموقع

- **الأسرار مخفية**: `SECRET_KEY` و`DISCORD_WEBHOOK` و`DISCORD_BOT_TOKEN` كيتقرو غير من Environment Variables، وفالكود كتبان `********`.
- **بوت ديسكورد**: أمر `/dm` محدود للاونر (ولا IDs مسموحة)، والتوكن ما كيتكتبش فالكود.
- **CSRF**: الفورم ديال «اتصل بنا» فيه رمز سري، وأي إرسال بلا رمز كيترفض.
- **فخ البوتات**: خانة مخفية (`website`) إلا تعمّرت كيتبلوكا الإرسال بصمت.
- **حد الإرسال**: 4 رسائل كل 10 دقايق لكل IP، وصفحة `/test-discord` مرة كل دقيقة.
- **مانعات XSS/Clickjacking**: Security Headers (CSP, X-Frame-Options, nosniff, Referrer-Policy...).
- **كوكي محمي**: HttpOnly + SameSite + Secure على Render.
- **منع الكليك اليمين**: قائمة المتصفح ممنوعة فالصفحات (ماعدا خانة الكتابة باش تقدر تلصق).
- **حد حجم الطلب**: 32KB باش ما يتبعتش payload كبير.

> ⚠️ الحماية فالمتصفح (منع الكليك اليمين) كتوقف الزوار العاديين، ولكن أي واحد عندو خبرة يقدر يتجاوزها. الحماية الحقيقية هي اللي فالخادم (CSRF + rate limit + headers).

