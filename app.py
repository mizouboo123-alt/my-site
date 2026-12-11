"""
موقعي - ملف واحد كامل (عربي / English)
التشغيل:  pip install flask   ثم   python app.py
"""
from flask import (Flask, send_from_directory, render_template, request, redirect, url_for,
                   flash, Response, session)
from jinja2 import DictLoader
from werkzeug.middleware.proxy_fix import ProxyFix
import os, json, io, urllib.request, urllib.error, hmac, secrets, threading, time, sys, base64
from datetime import datetime

# باش الطباعة بالعربية ما تطيحش فـ Windows (cp1252)
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

app = Flask(__name__)
# 🔒 كل الأسرار كتقرا من Environment Variables فقط.
# فالكود ما كيبانش حتى سر: غير ********
_secret = os.environ.get("SECRET_KEY", "").strip()
if not _secret:
    _secret = secrets.token_hex(32)
    print("WARNING: SECRET_KEY is not set - using a temporary key. Set it in Render > Environment.", flush=True)
app.secret_key = _secret

# خلف Render (proxy) باش نعرفو الـ HTTPS والـ IP الحقيقي ديال الزائر
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    # Secure cookie غير ملي كتكون النسخة على HTTPS (Render)
    SESSION_COOKIE_SECURE=os.environ.get("RENDER", "").lower() == "true",
    MAX_CONTENT_LENGTH=6 * 1024 * 1024,
    PREFERRED_URL_SCHEME="https",
)

# ---------------- إعدادات تقدر تبدلها ----------------
DISCORD_INVITE = "https://discord.gg/KXG6T8kUY"
# رقم حسابك في ديسكورد (User ID) باش كي يكليكي واحد على بطاقة المدير يدخل لحسابك.
# مثال: OWNER_DISCORD_ID = "123456789012345678"
OWNER_DISCORD_ID = "1562196582026182675"
# رقم حساب King VON (الأدمن) فديسكورد — كيولي كليكابل على البطاقة.
ADMIN_DISCORD_ID = "1358525711257702610"
# رقم حساب Ghost (الأدمن الثاني) فديسكورد.
GHOST_DISCORD_ID = "823213390842953768"
# رابط Webhook تاع ديسكورد (سرّي) — ما كيتكتبش فالكود، كيتقرا من Environment Variable
# فـ Render: Dashboard ← Environment ← Add Environment Variable ← DISCORD_WEBHOOK
# محلياً: فـ PowerShell دير  $env:DISCORD_WEBHOOK="https://discord.com/api/webhooks/..."
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK", "").strip()
# 🚪 كلمة الباب المخفي (/vault). الافتراضية هي جواب اللغز: اسم السيرفر + 13
# تقدر تبدلها من Environment Variable: VAULT_CODE
VAULT_CODE = os.environ.get("VAULT_CODE", "GHOSTS13").strip().upper()

# رابط الموقع العمومي (كيستعمل فـ sitemap و Open Graph و canonical)
SITE_URL = os.environ.get("SITE_URL", "https://my-site-iz0h.onrender.com").rstrip("/")
# كود التحقق ديال Google Search Console (HTML tag) — كيتحط من Environment Variables
GOOGLE_SITE_VERIFICATION = os.environ.get("GOOGLE_SITE_VERIFICATION", "").strip()

# ---------------- صور مدمجة ----------------
DISCORD_LOGO = "/media/discord_logo.jpg"
AVATAR = "/media/avatar.jpg"
ADMIN_AVATAR = "/media/admin_avatar.jpg"
GHOST_AVATAR = "/media/ghost_avatar.jpg"

# ---------------- النصوص بالعربية والإنجليزية ----------------
TEXT = {
    "ar": {
        "dir": "rtl", "name": "GHOSTS", "lang_btn": "English", "other": "en",
        "home": "الرئيسية", "services_nav": "الخدمات", "contact_nav": "اتصل بنا",
        "tagline": "أنت دابا كتشوف السيرفر من الداخل. ما تحركش بزاف — الكاميرات كتسجّل.",
        "hero_p": "بث مباشر من غرف GHOSTS: سهرات، ألغاز، وأشياء ما كتظهرش فالضو. الباب مفتوح… ولكن ماشي للجميع.",
        "desc": "موقع GHOSTS: مساعدة تقنية، دروس مبسطة بالعربية، واستفسارات. انضم لسيرفر ديسكورد 𝐆𝐇𝐎𝐒𝐓𝐒.",
        "keywords": "مساعدة تقنية, تعلم, دروس عربية, ديسكورد, سيرفر GHOSTS, استفسار",
        "badge1": "سيرفر ديسكورد", "badge2": "عربي / English",
        "hero_join": "انضم للسيرفر",
        "stats": [
            {"n": "24/7", "t": "بث مباشر"},
            {"n": "13", "t": "أرواح مسجّلة"},
            {"n": "07", "t": "ألغاز أسبوعية"},
            {"n": "∞", "t": "رتب نادرة"},
        ],
        "cta_title": "عندك مشكل ولا سؤال؟",
        "cta_text": "اكتبلنا رسالة قصيرة، ونجاوبوك فأقرب وقت.",
        "cta_btn": "تواصل معنا",
        "links_title": "روابط سريعة", "join_title": "ديسكورد",
        "footer_note": "موقع سيرفر 𝐆𝐇𝐎𝐒𝐓𝐒 · سهرة، ألغاز، وصحاب جدد.",
        "footer_small": "كل الحقوق محفوظة",
        "sound_on": "شغّل الصوت", "sound_off": "كتم الصوت",
        "intro_lines": ["في الظلام… شيء ما يراقبك.", "ما كل من دخل خرج كما كان."],
        "intro_enter": "ادخل إن جرؤت", "intro_skip": "تخطي",
        "intro_hint": "الموسيقى كتبدا مع الدخول — ولا شغّلها دابا",
        "intro_sound": "شغّل الموسيقى",
        "intro_sound_on": "🔇 فعّل الصوت",
        "intro_sound_off": "🔊 أوقف الصوت",
        "intro_join": "انضم إلى الأرواح",
        "intro_whisper": ["هل سمعت ذلك؟", "لا تلتفت…", "نحن هنا قبلك", "اسمك مسجّل عندنا", "قريبًا ستراهم", "أحدهم خلفك الآن"],
        "copy_warn": "🚫 الكليك اليمين ممنوع فهاد الموقع",
        "rate": "بزاف من المحاولات. استنى شوية وعاود.",
        "souls_online": "أرواح حاضرة",
        "whispers": ["هل سمعت ذلك؟", "لا تلتفت…", "أحدهم خلفك", "13 روح كيتفرجو معاك", "الباب اللي فآخر الصفحة مفتوح", "الموقع كيتنفس", "ما كل باب كيبان، بعضهم كيتفتح"],
        "secrets_title": "أسرار السيرفر",
        "secrets_lead": "ما كلشي كيبان فالضو. هادو تفاصيل صغيرة، ولكن غير اللي كيدخل بزاف كيلاحظها.",
        "secrets": [
            {"icon": "🕯️", "title": "همسات بعد منتصف الليل", "text": "الروم الصوتي كيتفتح بلا إعلان. اللي كيدخل كيسمع حاجة… وماشي ديما نفس الحاجة."},
            {"icon": "🗝️", "title": "رتب ما كتظهرش", "text": "كاين رتب مخفية فقائمة الأعضاء. ما كتشوفهاش حتى تلقى الباب الصحيح."},
            {"icon": "🚪", "title": "الروم 13", "text": "روم كيبان غير للي عرفو الكلمة. المحاولة الغالطة كترجعك للبداية."},
        ],
        "secrets_hint": "الباب المخفي كيتسنا فالآخر. المفتاح = اسم السيرفر + عدد الأرواح.",
        "secrets_btn": "جرّب تفتح الباب",
        "soul_line": "أنت الروح رقم",
        "vault_title": "الباب المخفي",
        "vault_lead": "واحد باب ما كاينش فالخريطة. إلا كنت سمعت الهمسات، راك عارف شنو تدير. كتب اسمك فديسكورد باش تاخد رتبة الروم 13.",
        "vault_label": "الكلمة السرية",
        "vault_name": "اسمك فديسكورد",
        "vault_name_ph": "باش نعطيوك رتبة الروم 13",
        "vault_ph": "• • • • • • • •",
        "vault_btn": "افتح الباب",
        "vault_wrong": "الباب ما تحلش… الكلمة غالطة. عاود سمع الهمسات.",
        "vault_ok_title": "الروم 13",
        "vault_ok_text": "كنت متأكد أنك غادي توصل. هاد الروم ماشي للجميع — غير اللي عرفو أن الأبواب كتسمع. مرحبا بيك. 🕯️",
        "vault_unlocked_hi": "مرحبا بيك،",
        "vault_role_note": "طلب الرتبة ديالك وصل للأدمن. إلا تأخرت، نادي فالسيرفر.",
        "vault_notify": "🚪 الباب المخفي تحل",
        "vault_no_name": "بدون اسم",
        "vault_back": "رجع للضو",
        "vault_rate": "الباب كيتنفس ببطء. استنى شوية وعاود.",
        "onair_nav": "البث",
        "onair_title": "ON AIR",
        "onair_lead": "غرفة التحكم. الكاميرا كتبان ليك بوحدك، وما كتصيفط حتى حاجة حتى تضغط «صيفط للبث». الصورة كتوصل مباشرة لبث GHOSTS فديسكورد.",
        "onair_consent": "بضغطك على «فعّل الكاميرا» كتوافق تصوّر روحك وتصيفط الصورة لبث السيرفر. ما كنحتافظوش بالصورة فالسيرفر — غير كتعدّي للويب هوك.",
        "onair_enable": "فعّل الكاميرا",
        "onair_capture": "خود الصورة",
        "onair_retake": "عاود",
        "onair_send": "صيفط للبث",
        "onair_name": "اسمك فديسكورد (اختياري)",
        "onair_name_ph": "باش نعرفو شكون دخل البث",
        "onair_sending": "كنصيفطو الصورة…",
        "onair_ok": "دخلت للبث. الأرواح شافوك. 👁️",
        "onair_err": "ما قدرناش نصيفطو الصورة. عاود جرّب.",
        "onair_nocam": "المتصفح ما كيدعمش الكاميرا، ولا الصفحة ماشي HTTPS.",
        "onair_denied": "الكاميرا مسدودة. سمح بها من إعدادات المتصفح وعاود.",
        "onair_off": "الكاميرا مطفيّة",
        "onair_live": "الكاميرا خدّامة",
        "onair_taken": "الصورة واجدة",
        "onair_tip": "خلي الضو قدامك، وما تحركش بزاف.",
        "onair_btn": "دخل للبث",
        "onair_soon": "قبل ما تصيفط، تقدر تعاود تصوّر. ما كاين حتى تصوير بلا موافقتك.",
        "services_lead": "هاذي هي الخدمات اللي كنقدمو فالسيرفر وفالموقع.",
        "contact_lead": "عمّر الفورم وغادي توصلنا رسالتك مباشرة فديسكورد.",
        "cta": "اضغط هنا",
        "services": [
            {"title": "مساعدة", "text": "عندك مشكل تقني أو في الدراسة؟ اكتبلنا وين علقت، ونعاونوك خطوة بخطوة حتى يتحل."},
            {"title": "تعلم", "text": "دروس مبسطة بالعربية، من الأساسيات حتى تولي تخدم وحدك، وتقدر تسقسي في أي وقت."},
            {"title": "استفسار", "text": "عندك سؤال صغير أو فكرة؟ ابعثها من صفحة اتصل بنا ونجاوبوك في أقرب وقت."},
        ],
        "services_title": "الخدمات", "contact_title": "اتصل بنا",
        "f_name": "اكتب اسمك في ديسكورد", "f_message": "الرسالة", "send": "إرسال",
        "err": "عمّر الاسم والرسالة.", "ok": "وصلتنا رسالتك، نجاوبوك قريب.",
        "discord": "انضم لسيرفر الديسكورد",
        "welcome": "مرحبا بكم في سيرفر 𝐆𝐇𝐎𝐒𝐓𝐒",
        "owner_role": "المدير",
        "team_title": "فريق السيرفر",
        "team_note": "هادي هي البلاصة اللي كتوصل فيها الرسائل مباشرة للأدمن.",
        "admin_role": "أدمن",
        "about_title": "عن السيرفر",
        "about_text": "سيرفر ديسكورد اجتماعي وغامض في نفس الوقت. ندخلو، نهدرو، نضحكو، ونكتشفو أسرار ما يعرفوهاش غير اللي داخل. نتمناو لك وقت ممتع معانا.",
        "ideas": [
            {"title": "دردشة وسهرات صوتية", "text": "ناس تهدر وتضحك، وبلاصة تلقى فيها صحابك كل ليلة."},
            {"title": "ألغاز وأسرار", "text": "لغز جديد كل أسبوع، واللي يحلو يتفتحلو روم سري."},
            {"title": "ألعاب وتحديات", "text": "نلعبو مع بعض وندير مسابقات بجوائز بسيطة."},
            {"title": "مساعدة وتعلم", "text": "عندك سؤال؟ لقى بلاصة تسقسي فيها وتتعلم من الناس."},
            {"title": "رتب وألقاب نادرة", "text": "كل ما تشارك أكثر، تفتحلك رتب خاصة ما يملكهاش الكل."},
        ],
        "join": "انضم للسيرفر",
    },
    "en": {
        "dir": "ltr", "name": "GHOSTS", "lang_btn": "عربي", "other": "ar",
        "home": "Home", "services_nav": "Services", "contact_nav": "Contact",
        "tagline": "You are now watching the server from the inside. Don't move too much — the cameras are recording.",
        "hero_p": "A live feed from the rooms of GHOSTS: nights, riddles, and things that don't show in the light. The door is open… but not for everyone.",
        "desc": "GHOSTS: tech help, simple lessons and answers to your questions. Join our Discord server.",
        "keywords": "tech help, learning, tutorials, discord, GHOSTS server, questions",
        "badge1": "Discord server", "badge2": "English / عربي",
        "hero_join": "Join the server",
        "stats": [
            {"n": "24/7", "t": "Live feed"},
            {"n": "13", "t": "Souls recorded"},
            {"n": "07", "t": "Weekly riddles"},
            {"n": "∞", "t": "Rare roles"},
        ],
        "cta_title": "Stuck on something?",
        "cta_text": "Send us a short message and we will get back to you soon.",
        "cta_btn": "Contact us",
        "links_title": "Quick links", "join_title": "Discord",
        "footer_note": "The GHOSTS server site · nights, riddles and new friends.",
        "footer_small": "All rights reserved",
        "sound_on": "Play sound", "sound_off": "Mute sound",
        "intro_lines": ["In the dark… something is watching.", "Not everyone who entered left the same."],
        "intro_enter": "Enter if you dare", "intro_skip": "Skip",
        "intro_hint": "Music starts as you enter — or play it now",
        "intro_sound": "Play the music",
        "intro_sound_on": "🔇 Enable sound",
        "intro_sound_off": "🔊 Mute sound",
        "intro_join": "Join the ghosts",
        "intro_whisper": ["Did you hear that?", "Don't look back…", "We were here first", "Your name is written here", "Soon you'll see them", "Someone is behind you"],
        "copy_warn": "🚫 Right-click is disabled on this site",
        "rate": "Too many attempts. Please wait a bit and try again.",
        "souls_online": "souls online",
        "whispers": ["Did you hear that?", "Don't look back…", "Someone is behind you", "13 souls are watching with you", "The door at the end of the page is open", "The site is breathing", "Not every door is seen — some are opened"],
        "secrets_title": "Server secrets",
        "secrets_lead": "Not everything shows in the light. Small details only the regulars notice.",
        "secrets": [
            {"icon": "🕯️", "title": "Whispers after midnight", "text": "The voice room opens without warning. Whoever enters hears something… and it is not always the same thing."},
            {"icon": "🗝️", "title": "Roles you cannot see", "text": "Hidden roles sit in the member list. You will not see them until you find the right door."},
            {"icon": "🚪", "title": "Room 13", "text": "A room that only appears to those who know the word. A wrong attempt sends you back."},
        ],
        "secrets_hint": "The hidden door waits at the end. The key = the server name + the number of souls.",
        "secrets_btn": "Try the door",
        "soul_line": "You are soul number",
        "vault_title": "The Hidden Door",
        "vault_lead": "A door that is not on the map. If you heard the whispers, you know what to do. Write your Discord name so you can receive the Room 13 role.",
        "vault_label": "Secret word",
        "vault_name": "Your Discord name",
        "vault_name_ph": "So we can give you the Room 13 role",
        "vault_ph": "• • • • • • • •",
        "vault_btn": "Open the door",
        "vault_wrong": "The door did not open… wrong word. Listen to the whispers again.",
        "vault_ok_title": "Room 13",
        "vault_ok_text": "I knew you would make it. This room is not for everyone — only those who learned that doors can hear. Welcome. 🕯️",
        "vault_unlocked_hi": "Welcome,",
        "vault_role_note": "Your role request reached the admin. If it is late, ping us on the server.",
        "vault_notify": "🚪 The hidden door opened",
        "vault_no_name": "no name",
        "vault_back": "Back to the light",
        "vault_rate": "The door is breathing slowly. Wait a bit and try again.",
        "onair_nav": "On Air",
        "onair_title": "ON AIR",
        "onair_lead": "The control room. Only you see your camera feed, and nothing is sent until you press “Send to the feed”. The photo goes straight into the GHOSTS Discord feed.",
        "onair_consent": "By pressing “Enable camera” you agree to take your photo and send it to the server feed. We do not keep the image on the server — it only passes through the webhook.",
        "onair_enable": "Enable camera",
        "onair_capture": "Take the photo",
        "onair_retake": "Retake",
        "onair_send": "Send to the feed",
        "onair_name": "Your Discord name (optional)",
        "onair_name_ph": "So we know who entered the feed",
        "onair_sending": "Sending the photo…",
        "onair_ok": "You are on air. The ghosts have seen you. 👁️",
        "onair_err": "We could not send the photo. Try again.",
        "onair_nocam": "This browser does not support the camera, or the page is not HTTPS.",
        "onair_denied": "The camera is blocked. Allow it in your browser settings and try again.",
        "onair_off": "Camera off",
        "onair_live": "Camera live",
        "onair_taken": "Photo ready",
        "onair_tip": "Keep the light in front of you, and don't move too much.",
        "onair_btn": "Enter the feed",
        "onair_soon": "You can retake before sending. Nothing is captured without your consent.",
        "services_lead": "These are the things we offer on the server and on this site.",
        "contact_lead": "Fill the form and your message lands straight in our Discord.",
        "cta": "Click here",
        "services": [
            {"title": "Help", "text": "Stuck on a technical or study problem? Tell us where, and we will guide you step by step."},
            {"title": "Learning", "text": "Simple lessons in plain language, from the basics until you can do it on your own."},
            {"title": "Questions", "text": "Have a quick question or an idea? Send it from the contact page and we will reply soon."},
        ],
        "services_title": "Services", "contact_title": "Contact us",
        "f_name": "Your Discord username", "f_message": "Message", "send": "Send",
        "err": "Please fill in your name and message.",
        "ok": "Message received. We will reply soon.",
        "discord": "Join our Discord server",
        "welcome": "Welcome to the 𝐆𝐇𝐎𝐒𝐓𝐒 server",
        "owner_role": "Manager",
        "team_title": "Server team",
        "team_note": "Messages land here, straight to the admin.",
        "admin_role": "Admin",
        "about_title": "About the server",
        "about_text": "A social Discord server with a touch of mystery. Come in, chat, laugh, and uncover secrets only members know. We hope you have a great time with us.",
        "ideas": [
            {"title": "Chats and voice nights", "text": "Good people, good laughs, and a place to meet friends every night."},
            {"title": "Riddles and secrets", "text": "A new riddle every week. Solve it and a hidden room opens for you."},
            {"title": "Games and challenges", "text": "Play together and join contests with small prizes."},
            {"title": "Help and learning", "text": "Got a question? Ask here and learn from the community."},
            {"title": "Rare roles and titles", "text": "The more you take part, the more special roles you unlock."},
        ],
        "join": "Join the server",
    },
}

# ---------------- التصميم (CSS) ----------------
CSS = r""":root{
  color-scheme:dark;
  --bg:#070a12;--bg2:#0c1120;--ink:#eaf0fb;--muted:#9aa7c2;
  --teal:#5fc2c9;--ghost:#8b9dff;--sun:#f2a541;--blood:#e03737;
  --line:rgba(255,255,255,.10);--glass:rgba(255,255,255,.045);
  --r:18px;--max:1180px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0;color:var(--ink);font-family:Tajawal,system-ui,sans-serif;line-height:1.85;font-size:17px;
  background:
    radial-gradient(900px 520px at 12% -8%,rgba(95,194,201,.18),transparent 60%),
    radial-gradient(760px 480px at 92% 4%,rgba(139,157,255,.16),transparent 62%),
    radial-gradient(720px 520px at 50% 108%,rgba(224,55,55,.14),transparent 60%),
    linear-gradient(rgba(6,9,15,.72),rgba(6,9,15,.9)),url('/bg.jpg') center/cover fixed no-repeat,
    var(--bg);
  min-height:100vh;
}
/* ---------- mystery layer ---------- */
body::before{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;filter:blur(14px);
  background:
    radial-gradient(38% 34% at 18% 28%,rgba(139,157,255,.11),transparent 70%),
    radial-gradient(34% 30% at 78% 62%,rgba(95,194,201,.09),transparent 70%),
    radial-gradient(30% 28% at 48% 84%,rgba(224,55,55,.07),transparent 70%);
  background-size:180% 180%;
  animation:siteMist 48s ease-in-out infinite alternate}
@keyframes siteMist{0%{background-position:0% 35%}100%{background-position:100% 65%}}
body::after{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;
  background:radial-gradient(ellipse at 50% 38%,transparent 40%,rgba(0,0,0,.52) 100%)}
main,footer{position:relative;z-index:1}
a{color:var(--teal)}
:focus-visible{outline:3px solid var(--sun);outline-offset:3px}

/* ---------- header ---------- */
.bar{position:sticky;top:0;z-index:60;display:flex;align-items:center;gap:1rem;padding:.8rem 5vw;
  background:rgba(7,10,18,.74);backdrop-filter:blur(16px);border-bottom:1px solid var(--line)}
.logo{display:inline-flex;align-items:center;gap:.5rem;font-family:Cairo,Tajawal,sans-serif;font-weight:900;
  font-size:1.3rem;letter-spacing:.08em;text-decoration:none;
  background:linear-gradient(120deg,var(--teal),var(--ghost));-webkit-background-clip:text;background-clip:text;color:transparent}
.logo .boo{font-size:1.15rem;filter:drop-shadow(0 0 10px rgba(139,157,255,.6));animation:float 4s ease-in-out infinite}
nav{display:flex;align-items:center;gap:1.5rem;margin-inline-start:auto}
nav a{color:var(--ink);text-decoration:none;font-weight:500;opacity:.85;position:relative;transition:color .2s}
nav a::after{content:"";position:absolute;inset-inline:0;bottom:-6px;height:2px;border-radius:2px;
  background:linear-gradient(90deg,var(--teal),var(--ghost));transform:scaleX(0);transition:transform .25s;transform-origin:center}
nav a:hover{opacity:1;color:var(--teal)}
nav a:hover::after{transform:scaleX(1)}
.langbtn{border:1px solid var(--line);padding:.15rem .85rem;border-radius:99px;font-weight:600;font-size:.9rem}
.navtoggle{display:none;background:none;border:1px solid var(--line);color:var(--ink);border-radius:10px;
  padding:.15rem .6rem;font-size:1.25rem;cursor:pointer;margin-inline-start:auto}
.dwrap{display:flex;align-items:center;gap:.6rem;margin-inline-start:.6rem}
.discord{display:inline-flex;width:2.6rem;height:2.6rem;border-radius:50%;overflow:hidden;background:#000;
  box-shadow:0 0 14px 2px rgba(220,30,30,.5),0 0 0 1px rgba(220,30,30,.7);transition:transform .15s}
.discord img{width:100%;height:100%;display:block;object-fit:cover}
.discord:hover{transform:scale(1.08)}
.dtext{display:none}

/* ---------- hero ---------- */
.hero{position:relative;max-width:var(--max);margin-inline:auto;padding:8vh 5vw 5vh;
  display:grid;grid-template-columns:1.3fr .7fr;gap:3rem;align-items:center}
.hero h1{font-family:Cairo,Tajawal,sans-serif;font-size:clamp(2rem,5vw,3.9rem);line-height:1.32;margin:.7rem 0 1rem;
  background:linear-gradient(120deg,#fff 8%,var(--teal) 46%,var(--ghost) 82%);-webkit-background-clip:text;background-clip:text;color:transparent}
.chips{display:flex;flex-wrap:wrap;gap:.6rem}
.chip{font-size:.85rem;padding:.24rem .9rem;border-radius:99px;border:1px solid var(--line);
  background:var(--glass);color:var(--muted)}
.chip-soul{display:inline-flex;align-items:center;gap:.45rem;border-color:rgba(224,55,55,.32);color:#e8a3a7}
.chip-soul i{width:7px;height:7px;border-radius:50%;background:var(--blood);
  box-shadow:0 0 10px 2px rgba(224,55,55,.6);animation:soulPulse 2.2s ease-in-out infinite}
@keyframes soulPulse{50%{opacity:.35;transform:scale(.82)}}
.lead{max-width:34rem;color:var(--muted);font-size:1.06rem;margin:0 0 1.8rem}
.actions{display:flex;flex-wrap:wrap;gap:.9rem;margin-bottom:2.2rem}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:.45rem;font:inherit;font-weight:800;
  background:linear-gradient(120deg,var(--teal),var(--ghost));color:#06121a;border:0;padding:.72rem 1.7rem;
  border-radius:12px;text-decoration:none;cursor:pointer;box-shadow:0 12px 30px -14px rgba(95,194,201,.9);
  transition:transform .15s,box-shadow .15s}
.btn:hover{transform:translateY(-2px);box-shadow:0 18px 38px -16px rgba(139,157,255,.95)}
.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line);box-shadow:none}
.btn.ghost:hover{border-color:var(--teal);color:var(--teal)}
.btn.small{padding:.42rem 1rem;font-size:.9rem;border-radius:10px}
.stats{list-style:none;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.7rem;margin:0;padding:0}
.stats li{background:var(--glass);border:1px solid var(--line);border-radius:14px;padding:.65rem .35rem;text-align:center}
.stats strong{display:block;font-size:1.15rem;line-height:1.4;direction:ltr;unicode-bidi:isolate}
.stats span{font-size:.76rem;color:var(--muted)}
.hero .boo{position:absolute;pointer-events:none;opacity:.16;animation:float 6s ease-in-out infinite}
.b1{top:6%;inset-inline-end:6%;font-size:2.6rem}
.b2{bottom:6%;inset-inline-start:2%;font-size:3.2rem;animation-delay:-2s}
.b3{top:46%;inset-inline-end:44%;font-size:1.9rem;animation-delay:-4s}
@keyframes float{50%{transform:translateY(-14px)}}

/* ---------- owner card ---------- */
.owner{position:relative;text-align:center;padding:2.4rem 1.3rem 1.5rem;max-width:19rem;margin-inline:auto;
  color:inherit;text-decoration:none;display:block;border-radius:18px;
  background:linear-gradient(160deg,rgba(60,12,18,.86),rgba(8,8,12,.94));
  border:1px solid rgba(214,40,40,.55);
  box-shadow:0 0 34px rgba(214,40,40,.22),inset 0 0 22px rgba(0,0,0,.6);
  transition:transform .2s,box-shadow .2s}
a.owner:hover{transform:translateY(-4px);box-shadow:0 0 48px rgba(255,60,60,.45),inset 0 0 22px rgba(0,0,0,.6)}
.owner::before,.owner::after{content:"";position:absolute;width:22px;height:22px;border:2px solid #d62828;pointer-events:none;border-radius:2px}
.owner::before{top:8px;inset-inline-start:8px;border-width:2px 0 0 2px}
.owner::after{bottom:8px;inset-inline-end:8px;border-width:0 2px 2px 0}
[dir=rtl] .owner::before{border-width:2px 2px 0 0}
[dir=rtl] .owner::after{border-width:0 0 2px 2px}
.crown{position:absolute;top:-1.1rem;inset-inline:0;font-size:1.9rem;filter:drop-shadow(0 0 8px rgba(242,165,65,.8))}
.avatar{width:6.4rem;height:6.4rem;margin:0 auto .8rem;border-radius:50%;overflow:hidden;background:#582a30;
  border:2px solid #d62828;box-shadow:0 0 18px 3px rgba(214,40,40,.6);animation:glow 3.5s ease-in-out infinite}
.avatar img{width:100%;height:100%;display:block;object-fit:cover}
@keyframes glow{50%{box-shadow:0 0 28px 8px rgba(255,50,50,.85)}}
.oname{margin:0;font:italic 800 1.75rem Georgia,"Times New Roman",serif;color:#7b8cff;
  text-shadow:0 0 12px rgba(80,100,255,.8);letter-spacing:.05em}
.orn{display:flex;align-items:center;gap:.5rem;margin:.5rem 0}
.orn i{flex:1;height:1px;background:linear-gradient(90deg,transparent,#d62828)}
.orn i:last-child{background:linear-gradient(90deg,#d62828,transparent)}
.orn b{color:#d62828;font-size:.7rem}
.orole{margin:0;display:inline-block;padding:.05rem 1.2rem;border:1px solid var(--sun);border-radius:99px;
  color:var(--sun);font-weight:800;letter-spacing:.05em;font-size:.95rem}

/* ---------- sections ---------- */
.section{max-width:var(--max);margin-inline:auto;padding:6vh 5vw;scroll-margin-top:84px}
.sec-title{font-family:Cairo,Tajawal,sans-serif;font-size:clamp(1.55rem,3vw,2.25rem);margin:0;
  transition:text-shadow .2s,transform .2s}
.sec-title:hover{text-shadow:2px 0 rgba(224,55,55,.55),-2px 0 rgba(95,194,201,.55);transform:skewX(-1.2deg)}
.sec-title::after{content:"";display:block;width:70px;height:4px;margin-top:.55rem;border-radius:4px;
  background:linear-gradient(90deg,var(--teal),var(--ghost))}
.sec-lead{color:var(--muted);max-width:52rem;margin:.9rem 0 2rem}
.features{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:1.05rem}
.card{position:relative;background:var(--glass);border:1px solid var(--line);border-radius:var(--r);
  padding:1.25rem 1.2rem;overflow:hidden;transition:transform .18s,border-color .18s,box-shadow .18s}
.card::before{content:"";position:absolute;inset:0 0 auto 0;height:3px;opacity:.8;
  background:linear-gradient(90deg,var(--teal),var(--ghost),var(--sun))}
.card:hover{transform:translateY(-5px);border-color:rgba(139,157,255,.45);
  box-shadow:0 22px 44px -26px rgba(139,157,255,.75)}
.card .ico{font-size:1.55rem;line-height:1}
.card h3{margin:.35rem 0 .35rem;font-size:1.08rem}
.card p{margin:0;color:var(--muted);font-size:.95rem}
/* ---------- secrets ---------- */
.secret-grid .card{background:linear-gradient(160deg,rgba(34,12,18,.55),rgba(8,10,18,.62));
  border-color:rgba(224,55,55,.18)}
.secret-grid .card::before{background:linear-gradient(90deg,var(--blood),var(--ghost),transparent);opacity:.55}
.secret-grid .card:hover{border-color:rgba(224,55,55,.45);
  box-shadow:0 22px 44px -26px rgba(224,55,55,.55)}
.secret-card .sigil{position:absolute;inset-inline-end:1rem;top:.8rem;color:var(--blood);
  font-size:1.05rem;opacity:.28;transition:opacity .3s,transform .35s}
.secret-card:hover .sigil{opacity:.95;transform:rotate(90deg)}
.secret-door{margin-top:1.5rem;padding:1.5rem 1.2rem;border:1px dashed rgba(224,55,55,.35);
  border-radius:18px;text-align:center;background:rgba(10,8,14,.35)}
.soul-line{margin:0;color:#e8a3a7;font-size:.9rem;letter-spacing:.03em}
.soul-line b{color:var(--blood);font-size:1.15rem;text-shadow:0 0 14px rgba(224,55,55,.65)}
.secret-hint{color:var(--muted);font-size:.92rem;margin:.5rem auto 1.1rem;max-width:34rem}
.cta{max-width:var(--max);margin:4vh auto 7vh;padding:2.3rem 1.6rem;border-radius:22px;text-align:center;
  background:linear-gradient(120deg,rgba(95,194,201,.14),rgba(139,157,255,.14));
  border:1px solid rgba(139,157,255,.28)}
.cta h2{font-family:Cairo,Tajawal,sans-serif;margin:0 0 .35rem;font-size:clamp(1.4rem,3vw,2rem)}
.cta p{color:var(--muted);margin:0 0 1.4rem}

/* ---------- team / contact ---------- */
.contact-grid{display:grid;grid-template-columns:1.1fr .9fr;gap:2.6rem;align-items:start}
.contact-side{background:var(--glass);border:1px solid var(--line);border-radius:22px;
  padding:1.7rem 1.2rem 1.9rem;text-align:center}
.contact-side .sec-title{font-size:1.2rem}
.contact-side .sec-title::after{width:46px;height:3px;margin-inline:auto}
.contact-side .side-lead{color:var(--muted);font-size:.92rem;line-height:1.8;margin:.75rem auto 1.4rem;max-width:17rem}
a.owner.admin:hover{box-shadow:0 0 48px rgba(139,157,255,.45),inset 0 0 22px rgba(0,0,0,.6)}
.contact-side .owner + .owner{margin-top:1.9rem}
.owner.admin{background:linear-gradient(160deg,rgba(30,26,70,.9),rgba(8,8,14,.96));
  border-color:rgba(139,157,255,.5);
  box-shadow:0 0 34px rgba(139,157,255,.18),inset 0 0 22px rgba(0,0,0,.6)}
.owner.admin::before,.owner.admin::after{border-color:#8b9dff}
.owner.admin .avatar{border-color:#8b9dff;box-shadow:0 0 18px 3px rgba(139,157,255,.5);
  animation:glowAdmin 3.8s ease-in-out infinite}
.owner.admin .oname{color:#aeb9ff;text-shadow:0 0 14px rgba(120,140,255,.8)}
.owner.admin .orn i{background:linear-gradient(90deg,transparent,#8b9dff)}
.owner.admin .orn i:last-child{background:linear-gradient(90deg,#8b9dff,transparent)}
.owner.admin .orn b{color:#8b9dff}
.owner.admin .orole{border-color:var(--teal);color:var(--teal)}
.owner.admin .crown{filter:drop-shadow(0 0 10px rgba(139,157,255,.85))}
@keyframes glowAdmin{50%{box-shadow:0 0 28px 8px rgba(139,157,255,.7)}}
.contact-note{color:var(--muted);margin-top:1.6rem}
@media(max-width:980px){
  .contact-grid{grid-template-columns:1fr;gap:2rem}
  .contact-side{max-width:26rem;margin-inline:auto;width:100%}
}

/* ---------- pages ---------- */
.page{max-width:var(--max);margin-inline:auto;padding:8vh 5vw;scroll-margin-top:84px}
.page h1{font-family:Cairo,Tajawal,sans-serif;font-size:clamp(1.8rem,4vw,2.7rem);margin:0 0 .4rem}
.page .sec-lead{margin-bottom:2rem}
.page .features{margin-top:1rem}
/* ---------- vault ---------- */
.vault{max-width:760px}
.vault-box{position:relative;text-align:center;padding:2.4rem 1.4rem 2.6rem;border-radius:22px;
  background:linear-gradient(165deg,rgba(28,10,16,.7),rgba(7,9,16,.85));
  border:1px solid rgba(224,55,55,.25);
  box-shadow:0 0 60px -30px rgba(224,55,55,.55),inset 0 0 40px rgba(0,0,0,.5);overflow:hidden}
.vault-box::before{content:"";position:absolute;inset:-40% -10% auto;height:70%;
  background:radial-gradient(circle,rgba(224,55,55,.14),transparent 65%);pointer-events:none}
.vault-sigil{font-size:3rem;line-height:1;filter:drop-shadow(0 0 18px rgba(224,55,55,.55));
  animation:float 5s ease-in-out infinite}
.vault-box h1{margin:.6rem 0 .3rem}
.vault-box .sec-lead{margin:.6rem auto 1.4rem;max-width:30rem}
.vault-form{max-width:22rem;margin:0 auto;text-align:start}
.vault-form .btn{justify-self:stretch}
.vault-open{position:relative;margin-top:.5rem}
.vault-eye{font-size:2.6rem;line-height:1;filter:drop-shadow(0 0 18px rgba(224,55,55,.7));
  animation:vaultGlow 3s ease-in-out infinite}
@keyframes vaultGlow{50%{opacity:.55;transform:scale(.92)}}
.vault-open h2{font-family:Cairo,Tajawal,sans-serif;margin:.6rem 0 .3rem}
.vault-open p{color:var(--muted);max-width:32rem;margin:.4rem auto 1.3rem}
.vault-hi{margin:.2rem 0 .5rem!important;font-size:1.02rem}
.vault-hi b{color:var(--ink)}
.vault-open .vault-role{display:inline-block;margin:.1rem auto 1.3rem!important;padding:.4rem 1rem;
  border-radius:99px;background:rgba(224,55,55,.10);border:1px solid rgba(224,55,55,.28);
  color:#e8a3a7;font-size:.86rem;max-width:none}
.vault-back{display:inline-block;margin-top:1rem;color:var(--muted);font-size:.9rem;text-decoration:none}
.vault-back:hover{color:var(--teal)}
form{display:grid;gap:1rem;max-width:34rem}
label{display:grid;gap:.35rem;font-weight:600}
input,textarea{font:inherit;padding:.7rem .9rem;border:1px solid var(--line);border-radius:12px;
  background:rgba(255,255,255,.03);color:inherit;width:100%}
input:focus,textarea:focus{outline:2px solid var(--teal);outline-offset:0;border-color:transparent}
.flash{padding:.7rem 1rem;border-radius:12px;margin:0 0 1rem}
.flash.ok{background:rgba(27,127,92,.92);color:#fff}
.flash.error{background:rgba(190,35,35,.92);color:#fff}

/* ---------- footer ---------- */
footer{margin-top:5vh;border-top:1px solid var(--line);background:rgba(6,9,15,.65)}
.foot{max-width:var(--max);margin-inline:auto;padding:2.4rem 5vw;display:grid;
  grid-template-columns:1.5fr 1fr 1fr;gap:2rem}
.foot h4{margin:0 0 .55rem;font-size:.95rem;letter-spacing:.02em}
.foot p{margin:.6rem 0 0;color:var(--muted);font-size:.92rem;max-width:22rem}
.foot a{display:block;color:var(--muted);text-decoration:none;padding:.14rem 0;transition:color .2s}
.foot a.btn{display:inline-flex;color:#06121a;padding:.5rem 1.15rem}
.foot a:hover{color:var(--teal)}
.copy{border-top:1px solid var(--line);padding:.9rem 5vw;text-align:center;color:var(--muted);font-size:.85rem}
.copy a{color:var(--blood);text-decoration:none;opacity:.5;transition:opacity .2s,text-shadow .2s}
.copy a:hover{opacity:1;text-shadow:0 0 12px rgba(224,55,55,.8)}

.soundbtn{position:fixed;inset-inline-end:1rem;bottom:1rem;z-index:80;width:3.1rem;height:3.1rem;border-radius:50%;
  border:1px solid rgba(139,157,255,.45);background:rgba(10,14,24,.82);backdrop-filter:blur(10px);
  color:var(--ink);font-size:1.15rem;cursor:pointer;display:grid;place-items:center;
  box-shadow:0 10px 26px -12px rgba(139,157,255,.85);transition:transform .15s,border-color .15s}
.soundbtn:hover{transform:scale(1.07);border-color:var(--teal)}
.soundbtn[data-state="ready"]{animation:pulse 2.2s ease-in-out infinite}
@keyframes pulse{50%{box-shadow:0 0 0 10px rgba(139,157,255,.12)}}

.whisper-site{position:fixed;left:50%;bottom:1.15rem;transform:translate(-50%,10px);z-index:70;
  max-width:78vw;text-align:center;font-size:.82rem;letter-spacing:.06em;color:rgba(232,163,167,.85);
  text-shadow:0 0 14px rgba(224,55,55,.45);pointer-events:none;opacity:0;
  transition:opacity 1.2s ease,transform 1.2s ease}
.whisper-site.on{opacity:1;transform:translate(-50%,0)}
@media(max-width:520px){.whisper-site{bottom:4.7rem;font-size:.75rem;max-width:86vw}}

/* ---------- intro (cinematic) ---------- */
.intro{position:fixed;inset:0;z-index:200;overflow:hidden;cursor:crosshair;color:#e9eef0;
  background:radial-gradient(circle at 50% 45%,#0b1016 0%,#05070a 70%,#030507 100%);
  font-family:Tajawal,Tahoma,Arial,sans-serif;
  transition:opacity .7s ease,visibility .7s}
.intro.out{opacity:0;visibility:hidden;pointer-events:none}
html.no-intro .intro{display:none}
html.intro-lock body{overflow:hidden}
.intro *{box-sizing:border-box}
.intro canvas{position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none}
.intro .vignette{position:absolute;inset:0;pointer-events:none;z-index:1;
  background:radial-gradient(ellipse at center,transparent 35%,rgba(0,0,0,.88) 100%)}

/* ghosts drifting in the background */
.intro .drift{position:absolute;inset:0;overflow:hidden;pointer-events:none;z-index:1}
.intro .drift svg{position:absolute;width:120px;fill:#e9eef0;filter:blur(3px);opacity:0}
.intro .drift svg:nth-child(1){top:62%;animation:ifloat 26s linear 5s infinite}
.intro .drift svg:nth-child(2){top:18%;width:80px;animation:ifloat 34s linear 14s infinite reverse}
.intro .drift svg:nth-child(3){top:78%;width:170px;filter:blur(6px);animation:ifloat 42s linear 22s infinite}
@keyframes ifloat{
  0%{left:-200px;opacity:0;transform:translateY(0)}
  10%{opacity:.09}
  50%{transform:translateY(-40px)}
  90%{opacity:.09}
  100%{left:110%;opacity:0;transform:translateY(10px)}
}

/* flashlight: hidden things only visible near the cursor */
.intro .secret{position:absolute;inset:0;z-index:1;pointer-events:none;
  -webkit-mask-image:radial-gradient(circle 150px at var(--mx) var(--my),#000 0%,transparent 100%);
          mask-image:radial-gradient(circle 150px at var(--mx) var(--my),#000 0%,transparent 100%)}
.intro .secret span{position:absolute;font-weight:500;color:#b3262e;font-size:clamp(16px,3vw,24px);
  text-shadow:0 0 12px rgba(179,38,46,.6);white-space:nowrap}
.intro .secret svg{position:absolute;width:70px;fill:#e9eef0;opacity:.5}

/* lightning */
.intro .bolt{position:absolute;inset:0;z-index:5;background:#dfeaf2;opacity:0;pointer-events:none;
  mix-blend-mode:screen}
.intro .bolt.go{animation:ibolt .9s linear}
@keyframes ibolt{0%{opacity:0}6%{opacity:.75}12%{opacity:.05}20%{opacity:.5}34%{opacity:0}100%{opacity:0}}

.intro .stage{position:relative;z-index:2;height:100%;display:flex;flex-direction:column;
  align-items:center;justify-content:center;text-align:center;padding:24px;gap:18px}
.intro .eyes{display:flex;gap:26px;height:10px;margin:0 0 4px;opacity:0;
  animation:ieyes 4.2s ease-in-out .8s forwards}
.intro .eyes i{width:9px;height:9px;border-radius:50%;background:#9fd6e6;
  box-shadow:0 0 14px 4px rgba(159,214,230,.55);animation:iblink 4.2s ease-in-out .8s forwards}
@keyframes ieyes{0%{opacity:0}18%{opacity:1}78%{opacity:1}100%{opacity:0}}
@keyframes iblink{0%,30%,38%,100%{transform:scaleY(1)}34%{transform:scaleY(.08)}}

.intro h1{direction:ltr;font-family:Cinzel,Georgia,serif;font-weight:600;margin:0;line-height:1;
  font-size:clamp(46px,13vw,128px);letter-spacing:.16em;margin-right:-.16em;position:relative;
  text-shadow:none}
.intro h1 span{display:inline-block;opacity:0;filter:blur(18px);transform:translateY(14px);
  animation:iappear 1.4s cubic-bezier(.2,.7,.2,1) forwards}
.intro h1 span:nth-child(1){animation-delay:2.7s}
.intro h1 span:nth-child(2){animation-delay:2.95s}
.intro h1 span:nth-child(3){animation-delay:3.2s}
.intro h1 span:nth-child(4){animation-delay:3.45s}
.intro h1 span:nth-child(5){animation-delay:3.7s}
.intro h1 span:nth-child(6){animation-delay:3.95s}
@keyframes iappear{0%{opacity:0;filter:blur(18px);transform:translateY(14px)}60%{opacity:1}
  100%{opacity:1;filter:blur(0);transform:translateY(0);text-shadow:0 0 28px rgba(159,214,230,.35)}}
.intro h1.flick span{animation:iappear 0s forwards,iflick 7s steps(1) infinite}
@keyframes iflick{0%,91%,95%,100%{opacity:1}92%{opacity:.35}93%{opacity:1}94%{opacity:.5}}
.intro h1.glitch{animation:ishake .35s steps(2) 1}
.intro h1.glitch span{text-shadow:3px 0 rgba(179,38,46,.8),-3px 0 rgba(159,214,230,.8)}
@keyframes ishake{0%{transform:translate(0)}25%{transform:translate(-6px,2px) skewX(6deg)}
  50%{transform:translate(5px,-2px) skewX(-5deg)}75%{transform:translate(-3px,1px)}100%{transform:translate(0)}}

.intro h1 b{position:absolute;top:88%;width:4px;height:0;border-radius:0 0 4px 4px;
  background:linear-gradient(#b3262e,rgba(179,38,46,0));opacity:0;animation:idrip 6s ease-in infinite}
.intro h1 b:nth-of-type(1){left:14%;animation-delay:6.5s}
.intro h1 b:nth-of-type(2){left:41%;animation-delay:9s}
.intro h1 b:nth-of-type(3){left:63%;animation-delay:7.8s}
.intro h1 b:nth-of-type(4){left:88%;animation-delay:11s}
@keyframes idrip{0%{height:0;opacity:0}8%{opacity:1}65%{height:80px;opacity:.9}100%{height:100px;opacity:0}}

.intro .lines{font-weight:300;font-size:clamp(16px,3.4vw,24px);line-height:1.9;color:#8a9aa3;max-width:30em}
.intro .lines p{margin:0;opacity:0;animation:ifade 2s ease forwards}
.intro .lines p:nth-child(1){animation-delay:5.4s}
.intro .lines p:nth-child(2){animation-delay:6.8s}
@keyframes ifade{to{opacity:1}}

.intro .whisper{height:1.6em;font-weight:300;font-size:clamp(14px,2.6vw,18px);color:#b3262e;
  letter-spacing:.04em;opacity:0;transition:opacity 1.4s ease;text-shadow:0 0 10px rgba(179,38,46,.5)}
.intro .whisper.on{opacity:.85}

.intro .iactions{display:flex;gap:14px;flex-wrap:wrap;justify-content:center;margin:2px 0 0;
  opacity:0;animation:ifade 2s ease 8.6s forwards}
.intro .btn{font-family:inherit;font-weight:500;font-size:17px;color:#e9eef0;text-decoration:none;
  padding:12px 38px;border:1px solid rgba(233,238,240,.35);border-radius:2px;background:none;
  box-shadow:none;cursor:pointer;display:inline-block;
  transition:background .3s,border-color .3s,box-shadow .3s,color .3s}
.intro .btn:hover,.intro .btn:focus-visible{background:#e9eef0;color:#06080b;
  border-color:#e9eef0;box-shadow:0 0 30px rgba(159,214,230,.45);outline:none}
.intro .btn.alt{border-color:rgba(179,38,46,.6);color:#e8a3a7;background:none}
.intro .btn.alt:hover,.intro .btn.alt:focus-visible{background:#b3262e;
  border-color:#b3262e;color:#fff;box-shadow:0 0 30px rgba(179,38,46,.5)}

.intro .tools{position:absolute;bottom:14px;left:16px;z-index:6;display:flex;gap:14px}
.intro .tools button{background:none;border:0;color:#8a9aa3;font:inherit;font-size:13px;
  cursor:pointer;opacity:.65;padding:4px 2px}
.intro .tools button:hover,.intro .tools button:focus-visible{opacity:1;outline:none}

.intro .pulse{position:absolute;inset:0;z-index:1;pointer-events:none;
  box-shadow:inset 0 0 140px 20px rgba(179,38,46,.55);opacity:0;
  animation:ibeat 1.8s ease-in-out 6s infinite}
@keyframes ibeat{0%,100%{opacity:0}10%{opacity:.7}22%{opacity:.15}34%{opacity:.5}60%{opacity:0}}

.intro .status{direction:ltr;font-family:"Courier New",monospace;font-size:13px;color:#8a9aa3;
  min-height:1.4em;opacity:0;animation:ifade 1.5s ease 9.4s forwards}
.intro .status em{font-style:normal;color:#9fd6e6}

.intro .rise{position:absolute;z-index:4;width:60px;fill:#e9eef0;pointer-events:none;filter:blur(1px);
  animation:irise 2.6s ease-out forwards;transform:translate(-50%,-50%)}
@keyframes irise{0%{opacity:.7;transform:translate(-50%,-50%) scale(.6)}
  100%{opacity:0;transform:translate(-50%,-260px) scale(1.5) rotate(8deg)}}

.intro .flash{position:absolute;z-index:5;left:50%;top:50%;width:min(70vw,420px);fill:#e9eef0;
  pointer-events:none;opacity:0;transform:translate(-50%,-50%)}
.intro .flash.go{animation:iflash .45s steps(1)}
@keyframes iflash{0%{opacity:.9;transform:translate(-50%,-50%) scale(.9)}25%{opacity:0}
  40%{opacity:.7;transform:translate(-48%,-50%) scale(1.15)}60%,100%{opacity:0}}

@media(max-width:520px){.intro h1{letter-spacing:.09em;margin-right:-.09em}.intro .lines{font-size:14px}
  .intro .secret span{font-size:16px}}
@media(prefers-reduced-motion:reduce){
  .intro h1 span,.intro .lines p,.intro .iactions,.intro .status{animation:none!important;opacity:1;
    filter:none;transform:none}
  .intro .eyes,.intro .drift,.intro .bolt,.intro .pulse,.intro h1 b,.intro .secret{display:none}
}
@media(max-height:700px){
  .intro .stage{gap:10px;padding:16px 18px 58px}
  .intro h1{font-size:clamp(38px,10vw,84px)}
  .intro .lines{font-size:14px;line-height:1.7}
  .intro .whisper{font-size:13px;height:1.2em}
  .intro .btn{padding:10px 26px;font-size:15px}
  .intro .status{font-size:11px}
}

/* ---------- motion ---------- */
.js .reveal{opacity:0;transform:translateY(16px);transition:opacity .6s ease,transform .6s ease}
.js .reveal.in{opacity:1;transform:none}

/* ---------- responsive ---------- */
@media(max-width:980px){
  .hero{grid-template-columns:1fr;padding-top:6vh;gap:2rem}
  .hero .owner{order:-1}
  .foot{grid-template-columns:1fr 1fr}
}
@media(max-width:820px){
  nav{position:fixed;inset-inline:0;top:58px;flex-direction:column;align-items:stretch;gap:.9rem;
    padding:1.2rem 6vw;background:rgba(7,10,18,.98);border-bottom:1px solid var(--line);display:none}
  nav.open{display:flex}
  .navtoggle{display:block}
  .stats{grid-template-columns:repeat(2,minmax(0,1fr))}
  .foot{grid-template-columns:1fr}
  .b3{display:none}
}
@media(prefers-reduced-motion:reduce){
  *{animation:none!important}
  .js .reveal{opacity:1;transform:none;transition:none}
}
"""

# ---- طبقة التصميم الجديدة: GHOSTS // LIVE FEED ----
CSS += r"""
:root{
  --bg:#040806;--bg2:#08120c;--ink:#d9ffe9;--muted:#7ea58f;
  --teal:#7dffb2;--ghost:#57d9ff;--sun:#ffb347;--blood:#ff4d4d;
  --line:rgba(125,255,178,.16);--glass:rgba(10,26,18,.55);
  --r:3px;--max:1240px;--mono:"Share Tech Mono",ui-monospace,Consolas,monospace;
  --barh:56px;
}
body{
  font-family:Tajawal,system-ui,sans-serif;font-size:17px;line-height:1.8;color:var(--ink);
  background:
    linear-gradient(rgba(3,8,5,.9),rgba(3,8,5,.96)),
    repeating-linear-gradient(0deg,rgba(125,255,178,.05) 0 1px,transparent 1px 3px),
    radial-gradient(900px 600px at 18% -10%,rgba(125,255,178,.12),transparent 62%),
    radial-gradient(700px 500px at 100% 10%,rgba(87,217,255,.08),transparent 60%),
    var(--bg);
}
/* ثابت ومركّب مرة وحدة: ما كيعاودش يرسم مع السكرول */
.bgart{position:fixed;inset:0;z-index:0;pointer-events:none;
  background:linear-gradient(rgba(3,8,5,.82),rgba(3,8,5,.92)),url('/bg.jpg') center/cover no-repeat;
  transform:translateZ(0)}
body::before{content:"";position:fixed;inset:0;z-index:9998;pointer-events:none;opacity:.26;
  filter:none;animation:none;
  background:repeating-linear-gradient(0deg,rgba(0,0,0,.55) 0 1px,transparent 1px 3px)}
body::after{content:"";position:fixed;inset:0;z-index:9997;pointer-events:none;
  animation:none;
  background:radial-gradient(ellipse at 50% 45%,transparent 46%,rgba(0,0,0,.62) 100%)}
@keyframes scanMove{to{background-position:0 9px}}
@keyframes crtFlicker{0%,95%,100%{opacity:1}96%{opacity:.84}97%{opacity:1}98%{opacity:.9}99%{opacity:1}}
main,footer{position:relative;z-index:1}

/* thermal view */
body.thermal{
  --teal:#ffb347;--ghost:#ff7a45;--ink:#ffe9d6;--muted:#c9a08a;
  --line:rgba(255,179,71,.22);--glass:rgba(40,16,6,.55);
  background:
    linear-gradient(rgba(12,4,1,.87),rgba(8,3,1,.94)),
    repeating-linear-gradient(0deg,rgba(255,179,71,.05) 0 1px,transparent 1px 3px),
    radial-gradient(900px 600px at 18% -10%,rgba(255,107,61,.17),transparent 62%),
    radial-gradient(700px 500px at 100% 10%,rgba(255,179,71,.11),transparent 60%),
    #0a0503;
}
body.thermal .bgart{background:linear-gradient(rgba(12,4,1,.82),rgba(8,3,1,.92)),url('/bg.jpg') center/cover no-repeat}
body.thermal .avatar img,body.thermal .discord img{filter:sepia(1) saturate(2.6) hue-rotate(-22deg) contrast(1.08)}
body.thermal .feed-ghost{fill:#ffb347}
body.thermal .card{background:linear-gradient(180deg,rgba(38,16,6,.6),rgba(10,4,2,.8))}

/* header */
.bar{position:sticky;top:0;z-index:60;display:flex;align-items:center;gap:.9rem;padding:.45rem 3vw;
  background:rgba(3,8,5,.94);backdrop-filter:blur(7px);border-bottom:1px solid var(--line);
  box-shadow:0 14px 40px -34px #000}
.bar::after{content:"";position:absolute;inset:auto 0 -1px;height:1px;
  background:linear-gradient(90deg,transparent,var(--teal),transparent);opacity:.45}
.logo{display:inline-flex;align-items:baseline;gap:.45rem;direction:ltr;font-family:var(--mono);font-weight:400;
  font-size:1.22rem;letter-spacing:.16em;text-decoration:none;color:var(--ink);
  background:none;-webkit-text-fill-color:currentColor;text-shadow:0 0 14px rgba(125,255,178,.55)}
.logo .boo{font-size:.95rem;animation:none;filter:drop-shadow(0 0 8px rgba(125,255,178,.7))}
.logo .surv{font-size:.58rem;letter-spacing:.12em;color:var(--teal);opacity:.65}
nav{display:flex;align-items:center;gap:.2rem;margin-inline-start:auto}
nav a{font-family:var(--mono);font-size:.78rem;letter-spacing:.04em;color:var(--muted);
  text-decoration:none;padding:.28rem .6rem;border:1px solid transparent;border-radius:2px;
  opacity:1;transition:color .15s,background .15s,border-color .15s}
nav a b{display:block;font-size:.55rem;font-weight:400;letter-spacing:.12em;color:var(--teal);opacity:.8}
nav a::after{display:none}
nav a:hover,nav a:focus-visible{color:var(--ink);background:rgba(125,255,178,.08);border-color:var(--line)}
nav a.langbtn{border:1px solid var(--line);color:var(--ink);margin-inline-start:.35rem;font-size:.7rem}
nav a.langbtn b{font-size:.5rem}
.sys{display:flex;align-items:center;gap:.65rem;font-family:var(--mono);font-size:.68rem;
  letter-spacing:.08em;color:var(--muted);margin-inline-start:.3rem}
.rec{display:inline-flex;align-items:center;gap:.32rem;color:var(--blood);letter-spacing:.14em}
.rec i{width:7px;height:7px;border-radius:50%;background:var(--blood);box-shadow:0 0 10px var(--blood);
  animation:recBlink 1.5s steps(2) infinite}
@keyframes recBlink{50%{opacity:.15}}
.tc{color:var(--teal);letter-spacing:.1em}
.signal{display:inline-flex;align-items:flex-end;gap:2px;height:11px}
.signal i{display:block;width:3px;background:var(--teal);opacity:.45;animation:sigBar 2.4s ease-in-out infinite}
.signal i:nth-child(1){height:4px;animation-delay:0s}
.signal i:nth-child(2){height:6px;animation-delay:.2s}
.signal i:nth-child(3){height:8px;animation-delay:.4s}
.signal i:nth-child(4){height:11px;animation-delay:.6s}
@keyframes sigBar{50%{opacity:.95}}
.viewbtn{font-family:var(--mono);font-size:.6rem;letter-spacing:.12em;color:var(--teal);cursor:pointer;
  border:1px solid var(--line);background:rgba(125,255,178,.05);padding:.3rem .5rem;border-radius:2px;
  transition:background .2s,color .2s}
.viewbtn:hover{background:rgba(125,255,178,.12)}
.viewbtn[aria-pressed="true"]{background:var(--sun);border-color:var(--sun);color:#160a02}
.discord{width:2.1rem;height:2.1rem;border-radius:3px;box-shadow:0 0 0 1px var(--line),0 0 16px -6px var(--blood)}
.navtoggle{border-radius:2px;border:1px solid var(--line);color:var(--ink);background:rgba(125,255,178,.05)}

/* hero feed */
.hero{display:block;max-width:var(--max);margin-inline:auto;padding:2.6vh 3vw 1vh;position:relative}
.feed-frame{position:relative;border:1px solid var(--line);background:linear-gradient(180deg,rgba(8,22,14,.78),rgba(3,8,5,.92));
  box-shadow:0 0 0 1px rgba(0,0,0,.7),0 40px 90px -60px #000,inset 0 0 90px rgba(0,0,0,.6);
  overflow:hidden}
.feed-frame::before{content:"";position:absolute;inset:7px;pointer-events:none;z-index:3;
  background:
    linear-gradient(var(--teal),var(--teal)) 0 0/18px 1px no-repeat,
    linear-gradient(var(--teal),var(--teal)) 0 0/1px 18px no-repeat,
    linear-gradient(var(--teal),var(--teal)) 100% 100%/18px 1px no-repeat,
    linear-gradient(var(--teal),var(--teal)) 100% 100%/1px 18px no-repeat;
  opacity:.55}
.feed-top,.feed-foot{display:flex;align-items:center;gap:1rem;padding:.42rem .9rem;
  font-family:var(--mono);font-size:.64rem;letter-spacing:.12em;color:var(--muted);
  border-bottom:1px solid var(--line);background:rgba(125,255,178,.035)}
.feed-foot{border-bottom:0;border-top:1px solid var(--line);margin-top:.2rem;flex-wrap:wrap}
.feed-top .cam{color:var(--teal)}
.feed-top .live{display:inline-flex;align-items:center;gap:.3rem;color:var(--blood);margin-inline-start:auto}
.feed-top .live i{width:6px;height:6px;border-radius:50%;background:var(--blood);animation:recBlink 1.3s steps(2) infinite}
.feed-top .sig{margin-inline-start:.2rem}
.feed-foot .warn{color:var(--sun);margin-inline-start:auto}
.feed-foot b{color:var(--blood);font-weight:400;letter-spacing:.16em}
.feed-foot .zone{color:var(--ghost);opacity:.75}
.feed-body{display:grid;grid-template-columns:1.45fr .55fr;gap:2.2rem;align-items:center;
  padding:2.8rem 2.2rem 2rem;position:relative;z-index:2}
.feed-main>.chips{order:-1;margin-bottom:1.2rem}
.kicker{font-family:var(--mono);font-size:.68rem;letter-spacing:.18em;color:var(--sun);margin:0 0 .8rem}
.wordmark{position:relative;direction:ltr;font-family:var(--mono);font-weight:400;
  font-size:clamp(3.1rem,9.4vw,7.6rem);line-height:.86;letter-spacing:.08em;margin:0;
  color:var(--ink);text-shadow:0 0 30px rgba(125,255,178,.35);width:max-content;max-width:100%}
.wordmark::before,.wordmark::after{content:attr(data-text);position:absolute;inset:0;pointer-events:none;
  opacity:.6}
.wordmark::before{color:var(--ghost);clip-path:inset(0 0 56% 0);animation:wmA 7s steps(1) infinite}
.wordmark::after{color:var(--blood);clip-path:inset(56% 0 0 0);animation:wmB 7s steps(1) infinite}
.hero h1.wordmark{font-family:var(--mono);font-weight:400;font-size:clamp(3.1rem,9.4vw,7.6rem);
  line-height:.86;letter-spacing:.08em;margin:0;color:var(--ink);
  background:none;-webkit-background-clip:border-box;background-clip:border-box;
  -webkit-text-fill-color:var(--ink);text-shadow:0 0 30px rgba(125,255,178,.35);
  width:max-content;max-width:100%;direction:ltr;position:relative}
@keyframes wmA{0%,88%,100%{transform:translate(0)}90%{transform:translate(3px,-2px)}93%{transform:translate(-2px,1px)}}
@keyframes wmB{0%,86%,100%{transform:translate(0)}88%{transform:translate(-3px,2px)}91%{transform:translate(2px,-1px)}}
.tagline{font-family:Cairo,Tajawal,sans-serif;font-size:clamp(1.15rem,2.5vw,1.75rem);font-weight:700;
  line-height:1.5;margin:.9rem 0 .5rem;color:var(--ink);max-width:32rem}
.lead{font-size:1rem;color:var(--muted);max-width:34rem;margin:0 0 1.5rem}
.actions{margin-bottom:1.4rem}
.btn{border-radius:2px;background:var(--teal);color:#02120a;border:1px solid var(--teal);
  font-family:var(--mono);font-weight:400;letter-spacing:.08em;text-transform:uppercase;font-size:.86rem;
  box-shadow:0 0 26px -10px var(--teal)}
.btn:hover{background:transparent;color:var(--teal);box-shadow:0 0 34px -8px var(--teal);transform:none}
.btn.ghost{background:rgba(125,255,178,.04);color:var(--ink);border-color:var(--line);box-shadow:none}
.btn.ghost:hover{border-color:var(--ghost);color:var(--ghost)}
.chips{gap:.45rem}
.chip{border-radius:2px;border:1px solid var(--line);background:rgba(125,255,178,.05);color:var(--muted);
  font-family:var(--mono);font-size:.64rem;letter-spacing:.08em;padding:.2rem .55rem}
.chip b{color:var(--teal);font-weight:400}
.chip-soul{color:#ffb1a9;border-color:rgba(255,77,77,.4)}
.chip-soul i{width:5px;height:5px;background:var(--blood);box-shadow:0 0 8px var(--blood)}
.stats{grid-template-columns:repeat(4,minmax(0,1fr));gap:0;border-top:1px solid var(--line);margin:0 2.2rem 1rem}
.stats li{background:none;border:0;border-inline-end:1px solid var(--line);border-radius:0;
  padding:.75rem .4rem;text-align:start}
.stats li:last-child{border-inline-end:0}
.stats strong{font-family:var(--mono);color:var(--teal);font-size:1.35rem;font-weight:400;line-height:1.3}
.stats span{font-family:var(--mono);font-size:.6rem;letter-spacing:.06em;color:var(--muted)}
.feed-ghost{position:absolute;inset-inline-end:4%;top:10%;width:min(36%,300px);fill:var(--teal);
  opacity:.05;filter:blur(1px);pointer-events:none;z-index:1;animation:float 9s ease-in-out infinite}
.hero .boo{display:none}

/* satellite link: globe + orbiting satellite */
.feed-side{display:flex;flex-direction:column;align-items:center;gap:1.2rem;min-width:0}
.satlink{position:relative;width:min(100%,15rem);aspect-ratio:1;margin-top:.2rem;
  font-family:var(--mono);color:var(--ghost)}
.satlink .globe{position:absolute;left:14%;top:18%;width:72%;aspect-ratio:1;border-radius:50%;overflow:hidden;
  background:radial-gradient(circle at 33% 27%,#12503a,#061a12 62%,#020a07 100%);
  box-shadow:inset 0 0 44px rgba(0,0,0,.85),0 0 0 1px rgba(125,255,178,.22),
    0 0 34px -12px rgba(125,255,178,.55)}
.satlink .map{position:absolute;top:0;left:0;width:200%;height:100%;color:rgba(125,255,178,.42);
  animation:globeSpin 30s linear infinite;filter:drop-shadow(0 0 2px rgba(125,255,178,.3))}
@keyframes globeSpin{to{transform:translateX(-50%)}}
.satlink .globe-grid{position:absolute;inset:0;border-radius:50%;
  background:
    repeating-linear-gradient(0deg,transparent 0 14px,rgba(125,255,178,.13) 14px 15px),
    repeating-linear-gradient(90deg,transparent 0 15px,rgba(125,255,178,.09) 15px 16px);
  -webkit-mask-image:radial-gradient(circle at 52% 48%,#000 54%,transparent 76%);
  mask-image:radial-gradient(circle at 52% 48%,#000 54%,transparent 76%)}
.satlink .globe::after{content:"";position:absolute;inset:0;border-radius:50%;
  background:
    radial-gradient(circle at 30% 22%,rgba(125,255,178,.30),transparent 44%),
    radial-gradient(circle at 74% 80%,rgba(0,0,0,.68),transparent 58%);
  box-shadow:inset -16px -12px 44px rgba(0,0,0,.9),inset 10px 8px 30px rgba(125,255,178,.10)}
.satlink .orbit{position:absolute;inset:0;pointer-events:none;z-index:3}
.satlink .orbit::before{content:"";position:absolute;left:1%;right:1%;top:20%;bottom:26%;
  border:1px dashed rgba(87,217,255,.38);border-radius:50%;transform:rotate(-13deg)}
.satlink .sat{position:absolute;left:50%;top:15%;width:2.3rem;color:var(--ghost);
  transform:translateX(-50%);filter:drop-shadow(0 0 9px rgba(87,217,255,.85));z-index:4}
.satlink .sat svg{display:block;width:100%;height:auto}
@supports (offset-path:ellipse(10px 10px at 50% 50%)){
  .satlink .sat{offset-path:ellipse(45% 31% at 50% 50%);offset-anchor:center;offset-rotate:0deg;
    transform:none;animation:satMove 13s linear infinite}
}
@keyframes satMove{to{offset-distance:100%}}
.satlink .sat-meta{position:absolute;inset-inline:0;bottom:2%;display:flex;align-items:baseline;
  justify-content:space-between;gap:.4rem;font-size:.55rem;letter-spacing:.12em;color:var(--muted);z-index:5}
.satlink .sat-meta span{color:var(--teal)}
.satlink .sat-meta i{font-style:normal;color:var(--ghost);opacity:.8}
body.thermal .satlink .globe{background:radial-gradient(circle at 33% 27%,#4d2409,#1a0b03 62%,#0a0402 100%)}
body.thermal .satlink .map{color:rgba(255,179,71,.36)}
body.thermal .satlink{color:#ff7a45}

/* subject / owner */
.owner{border-radius:2px;background:linear-gradient(180deg,rgba(30,6,9,.6),rgba(4,9,6,.85));
  border:1px solid rgba(255,77,77,.32);box-shadow:inset 0 0 50px rgba(255,77,77,.06);
  padding:2rem 1.1rem 1.2rem;max-width:18rem;font-family:var(--mono)}
a.owner:hover{transform:none;border-color:rgba(255,77,77,.6);box-shadow:0 0 40px -18px var(--blood),inset 0 0 50px rgba(255,77,77,.09)}
.owner::before,.owner::after{border-color:var(--blood);width:14px;height:14px;opacity:.6}
.owner .subj{position:absolute;top:.55rem;inset-inline:0;padding:0 1.1rem;font-family:var(--mono);font-size:.5rem;
  letter-spacing:.1em;color:var(--blood);opacity:.85;white-space:nowrap}
.crown{top:1.6rem;inset-inline:auto;inset-inline-end:.7rem;font-size:.75rem;opacity:.5;filter:none}
.avatar{width:5.2rem;height:5.2rem;border-radius:2px;border:1px solid rgba(255,77,77,.55);
  box-shadow:0 0 24px -8px var(--blood);background:#160507;animation:none;position:relative;overflow:hidden}
.avatar::after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.35) 0 1px,transparent 1px 3px);pointer-events:none}
.oname{font-family:var(--mono);font-style:normal;font-size:1.15rem;letter-spacing:.16em;
  color:#ffd9d4;text-shadow:0 0 12px rgba(255,77,77,.45)}
.orn{margin:.45rem 0}
.orn i{background:linear-gradient(90deg,transparent,rgba(255,77,77,.7))}
.orn i:last-child{background:linear-gradient(90deg,rgba(255,77,77,.7),transparent)}
.orn b{color:var(--blood)}
.orole{border-radius:2px;border:1px solid rgba(255,77,77,.5);color:#ff9d94;font-family:var(--mono);
  font-size:.58rem;letter-spacing:.12em;padding:.08rem .8rem}

/* sections + channel heads */
.section,.page{border-top:1px solid rgba(125,255,178,.07)}
.section{padding:6vh 3vw}
.ch-head{display:flex;align-items:center;gap:.8rem;flex-wrap:wrap;margin-bottom:.35rem}
.ch-head .ch{font-family:var(--mono);font-size:.58rem;letter-spacing:.12em;color:var(--teal);
  border:1px solid var(--line);background:rgba(125,255,178,.05);padding:.12rem .4rem;white-space:nowrap}
.ch-head .ch-rec{margin-inline-start:auto;font-family:var(--mono);font-size:.56rem;letter-spacing:.14em;color:var(--blood)}
.sec-title{font-family:Cairo,Tajawal,sans-serif;font-size:clamp(1.5rem,2.9vw,2.15rem);margin:0;
  color:var(--ink);transition:text-shadow .2s,transform .15s}
.sec-title:hover{text-shadow:2px 0 rgba(255,77,77,.5),-2px 0 rgba(87,217,255,.5);transform:skewX(-1deg)}
.sec-title::after{width:100%;height:1px;border-radius:0;margin-top:.45rem;
  background:linear-gradient(90deg,var(--teal),rgba(125,255,178,.05));opacity:.6}
.sec-lead{font-size:.97rem;max-width:60rem;margin:.7rem 0 1.8rem}
.features{gap:.8rem}
.card{border-radius:2px;background:linear-gradient(180deg,rgba(8,22,14,.62),rgba(4,10,7,.8));
  border:1px solid var(--line);padding:1.15rem 1.05rem;position:relative;overflow:hidden;
  box-shadow:inset 0 0 34px rgba(0,0,0,.35)}
.card::before{inset:6px;height:auto;opacity:.45;background:
  linear-gradient(var(--teal),var(--teal)) 0 0/14px 1px no-repeat,
  linear-gradient(var(--teal),var(--teal)) 0 0/1px 14px no-repeat,
  linear-gradient(var(--teal),var(--teal)) 100% 100%/14px 1px no-repeat,
  linear-gradient(var(--teal),var(--teal)) 100% 100%/1px 14px no-repeat}
.card::after{content:"● MOTION";position:absolute;top:.5rem;inset-inline-end:.65rem;
  font-family:var(--mono);font-size:.52rem;letter-spacing:.12em;color:var(--blood);
  opacity:0;transition:opacity .2s}
.card:hover{transform:none;border-color:rgba(125,255,178,.45);
  box-shadow:0 0 40px -24px var(--teal),inset 0 0 40px rgba(0,0,0,.4)}
.card:hover::after{opacity:1}
.card .ico{font-size:1.25rem;filter:drop-shadow(0 0 8px rgba(125,255,178,.35))}
.card h3{margin:.4rem 0 .3rem;font-size:1.02rem;color:var(--ink)}
.card h3::before{content:"▸ ";color:var(--teal);opacity:.55}
.card p{font-size:.9rem;color:var(--muted)}

/* secrets: classified */
.secret-grid .card{background:linear-gradient(180deg,rgba(30,5,8,.5),rgba(4,10,7,.82));
  border-color:rgba(255,77,77,.22)}
.secret-grid .card::before{opacity:.6;background:
  linear-gradient(var(--blood),var(--blood)) 0 0/14px 1px no-repeat,
  linear-gradient(var(--blood),var(--blood)) 0 0/1px 14px no-repeat,
  linear-gradient(var(--blood),var(--blood)) 100% 100%/14px 1px no-repeat,
  linear-gradient(var(--blood),var(--blood)) 100% 100%/1px 14px no-repeat}
.secret-grid .card:hover{border-color:rgba(255,77,77,.5);box-shadow:0 0 40px -24px var(--blood),inset 0 0 40px rgba(0,0,0,.4)}
.secret-card p{filter:blur(3.5px);opacity:.5;transition:filter .25s,opacity .25s;user-select:none}
.secret-card:hover p,.secret-card:focus-within p{filter:none;opacity:1}
.secret-card::after{content:"CLASSIFIED";opacity:.55;color:var(--blood)}
.secret-card:hover::after{opacity:1}
.secret-card .sigil{color:var(--blood);opacity:.35}
.secret-door{border-radius:2px;border:1px dashed rgba(255,77,77,.35);background:rgba(24,4,6,.35);
  box-shadow:inset 0 0 50px rgba(255,77,77,.04)}
.soul-line{font-family:var(--mono);font-size:.72rem;letter-spacing:.1em;color:#ffb1a9}
.soul-line b{font-size:1.15rem}
.secret-hint{font-size:.88rem}

/* cta */
.cta{border-radius:2px;border:1px solid rgba(255,179,71,.32);text-align:center;
  background:repeating-linear-gradient(135deg,rgba(255,179,71,.045) 0 12px,rgba(255,179,71,.08) 12px 24px),rgba(10,6,3,.62);
  box-shadow:inset 0 0 70px rgba(255,179,71,.05)}
.cta .kicker{color:var(--sun);margin-bottom:.5rem}
.cta h2{font-size:clamp(1.4rem,3vw,2rem)}
.cta p{color:var(--muted)}

/* honeypot: fully clipped, never affects scroll width */
.hp{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap;opacity:0;pointer-events:none}

/* contact / console */
.contact-grid{gap:2rem}
.contact-side{border-radius:2px;background:rgba(5,14,10,.7);border:1px solid var(--line);
  box-shadow:inset 0 0 50px rgba(0,0,0,.4)}
.contact-side .sec-title{font-size:1.1rem}
.contact-side .sec-title::after{width:100%}
.side-lead{font-size:.88rem}
.owner.admin{background:linear-gradient(180deg,rgba(4,24,22,.7),rgba(4,9,7,.9));
  border-color:rgba(87,217,255,.3);box-shadow:inset 0 0 50px rgba(87,217,255,.06)}
.owner.admin::before,.owner.admin::after{border-color:var(--ghost)}
.owner.admin .avatar{border-color:rgba(87,217,255,.55);box-shadow:0 0 24px -8px var(--ghost)}
.owner.admin .oname{color:#d6f6ff;text-shadow:0 0 12px rgba(87,217,255,.5)}
.owner.admin .orn i{background:linear-gradient(90deg,transparent,rgba(87,217,255,.7))}
.owner.admin .orn i:last-child{background:linear-gradient(90deg,rgba(87,217,255,.7),transparent)}
.owner.admin .orn b{color:var(--ghost)}
.owner.admin .orole{border-color:rgba(87,217,255,.5);color:#9fe9ff}
.contact-main h1,.page h1{font-family:var(--mono);font-weight:400;letter-spacing:.06em;
  text-shadow:0 0 20px rgba(125,255,178,.25)}
form{max-width:100%;gap:.8rem}
label{font-family:var(--mono);font-size:.68rem;letter-spacing:.1em;text-transform:uppercase;color:var(--teal)}
input,textarea{border-radius:2px;border:1px solid var(--line);background:rgba(2,8,5,.85);
  font-family:var(--mono);font-size:.92rem;color:var(--ink);box-shadow:inset 0 0 22px rgba(0,0,0,.5)}
input:focus,textarea:focus{outline:1px solid var(--teal);border-color:var(--teal);
  box-shadow:0 0 22px -8px var(--teal),inset 0 0 22px rgba(0,0,0,.5)}
.contact-note{font-family:var(--mono);font-size:.78rem;color:var(--muted)}
.flash{border-radius:2px;font-family:var(--mono);font-size:.8rem;letter-spacing:.03em}
.flash.ok{background:rgba(10,40,25,.95);border:1px solid var(--teal);color:var(--ink)}
.flash.error{background:rgba(45,5,8,.95);border:1px solid var(--blood);color:#ffd9d4}

/* vault */
.vault{max-width:820px}
.vault-box{border-radius:2px;border:1px solid rgba(255,77,77,.28);
  background:linear-gradient(180deg,rgba(4,12,8,.94),rgba(20,3,5,.94));
  box-shadow:0 0 70px -40px var(--blood),inset 0 0 80px rgba(0,0,0,.6);padding:0 0 2.2rem}
.vault-box .feed-top{margin-bottom:1.6rem}
.vault-box .vault-sigil,.vault-box h1,.vault-box .sec-lead,.vault-box .vault-form,.vault-box .vault-open,.vault-box .vault-back{padding-inline:1.3rem}
.vault-box h1{font-family:var(--mono);font-weight:400;letter-spacing:.08em}
.vault-sigil{filter:drop-shadow(0 0 18px rgba(255,77,77,.6))}
.vault-form{max-width:24rem}
.vault-form label{text-align:start}
.vault-open .vault-hi b{color:#ffd9d4}
.vault-open .vault-role{border-radius:2px;border-color:rgba(255,77,77,.35);color:#ffb1a9;
  font-family:var(--mono);font-size:.7rem;letter-spacing:.05em}
.vault-back{font-family:var(--mono);font-size:.75rem;letter-spacing:.06em}
.vault-back:hover{color:var(--teal)}

/* footer */
footer{margin-top:4vh;border-top:1px solid var(--line);background:rgba(2,6,4,.88)}
.foot{padding:2rem 3vw}
.foot h4{font-family:var(--mono);font-size:.66rem;letter-spacing:.14em;color:var(--teal);text-transform:uppercase}
.foot p{font-size:.86rem}
.foot a{font-size:.86rem;font-family:var(--mono);letter-spacing:.02em}
.foot a.btn{font-family:var(--mono);color:#02120a}
.copy{padding:.85rem 3vw;font-family:var(--mono);font-size:.62rem;letter-spacing:.1em;border-top:1px solid var(--line)}
.copy::before{content:"END OF TAPE // ";color:var(--teal);opacity:.8}
.copy a{color:var(--blood);opacity:.7}
.copy a:hover{opacity:1;text-shadow:0 0 14px var(--blood)}

/* audio + intercom */
.soundbtn{border-radius:2px;border:1px solid var(--line);background:rgba(3,10,6,.9);
  box-shadow:0 0 26px -12px var(--teal);width:2.9rem;height:2.9rem}
.soundbtn[data-state="ready"]{animation:pulse 2.2s ease-in-out infinite}
@keyframes pulse{50%{box-shadow:0 0 0 10px rgba(125,255,178,.10)}}
.whisper-site{font-family:var(--mono);font-size:.68rem;letter-spacing:.12em;color:#ffb1a9;
  text-shadow:0 0 14px rgba(255,77,77,.4);bottom:1rem;padding:.34rem .72rem;
  background:rgba(3,8,5,.88);border:1px solid rgba(255,77,77,.28);white-space:nowrap}
.whisper-site::before{content:"[INTERCOM] ";color:var(--blood);opacity:.8}

/* osd extras */
.reticle{position:fixed;left:0;top:0;z-index:90;width:34px;height:34px;margin:-17px 0 0 -17px;
  pointer-events:none;opacity:0;transition:opacity .2s;mix-blend-mode:screen;will-change:transform}
.reticle.on{opacity:1}
.reticle::before,.reticle::after{content:"";position:absolute;background:rgba(125,255,178,.55)}
.reticle::before{left:50%;top:0;width:1px;height:100%}
.reticle::after{top:50%;left:0;height:1px;width:100%}
.reticle span{position:absolute;inset:0;border:1px solid rgba(125,255,178,.35);border-radius:50%}
.coords{position:fixed;inset-inline-start:12px;bottom:10px;z-index:70;font-family:var(--mono);
  font-size:.58rem;letter-spacing:.1em;color:var(--muted);pointer-events:none}
html.intro-lock .reticle,html.intro-lock .coords{display:none}
.static{position:fixed;inset:0;z-index:150;pointer-events:none;opacity:0;visibility:hidden;
  background:
    repeating-linear-gradient(0deg,rgba(255,255,255,.14) 0 2px,transparent 2px 5px),
    repeating-linear-gradient(90deg,rgba(0,0,0,.5) 0 3px,transparent 3px 8px),
    #0a0f0c}
.static span{position:absolute;inset:0;display:grid;place-items:center;font-family:var(--mono);
  font-size:clamp(1.1rem,4vw,2.2rem);letter-spacing:.3em;color:var(--teal)}
body.signal-lost .static{opacity:1;visibility:visible;animation:staticJump .95s steps(2)}
@keyframes staticJump{0%{filter:invert(0)}15%{filter:invert(1)}30%{filter:invert(0)}45%{filter:invert(1)}60%{filter:invert(0)}100%{filter:invert(0)}}

/* intro reskin */
.intro{background:radial-gradient(circle at 50% 45%,#07130c 0%,#030805 70%,#010402 100%);
  font-family:Tajawal,Tahoma,Arial,sans-serif}
.intro h1{font-family:var(--mono);font-weight:400;letter-spacing:.22em;color:var(--ink);
  text-shadow:0 0 30px rgba(125,255,178,.25)}
.intro h1.glitch span{text-shadow:3px 0 rgba(255,77,77,.8),-3px 0 rgba(87,217,255,.8)}
.intro .lines{color:#8fb8a1}
.intro .whisper{color:#ff6b6b}
.intro .btn{border-radius:2px;font-family:var(--mono);letter-spacing:.08em}
.intro .btn.alt{border-color:rgba(255,77,77,.6);color:#ffb1a9}
.intro .pulse{box-shadow:inset 0 0 140px 20px rgba(255,77,77,.45)}
.intro .eyes i{background:var(--teal);box-shadow:0 0 14px 4px rgba(125,255,178,.55)}
.intro .status{font-family:var(--mono);color:#8fb8a1}
.intro .status em{color:var(--teal)}
.intro .tools button{font-family:var(--mono);letter-spacing:.05em}

/* on air // camera */
.onair-box{max-width:1000px;margin:0 auto}
.cam-shell{display:grid;grid-template-columns:1.12fr .88fr;gap:1.5rem;padding:1.4rem;position:relative;z-index:2}
.cam-frame{position:relative;aspect-ratio:4/3;background:#020604;border:1px solid var(--line);
  border-radius:2px;overflow:hidden;box-shadow:inset 0 0 60px rgba(0,0,0,.85)}
.cam-frame video,.cam-frame>img{display:block;width:100%;height:100%;object-fit:cover}
.cam-frame [hidden],.onair-side [hidden]{display:none!important}
.cam-frame video{transform:scaleX(-1);background:#020604}
.cam-frame::before,.cam-frame::after{content:"";position:absolute;width:16px;height:16px;pointer-events:none;z-index:4}
.cam-frame::before{top:8px;left:8px;border-top:1px solid var(--teal);border-left:1px solid var(--teal);opacity:.6}
.cam-frame::after{bottom:8px;right:8px;border-bottom:1px solid var(--teal);border-right:1px solid var(--teal);opacity:.6}
.cam-idle{position:absolute;inset:0;z-index:2;display:flex;flex-direction:column;align-items:center;justify-content:center;
  gap:.7rem;padding:1.2rem;text-align:center;color:var(--muted);
  background:repeating-linear-gradient(0deg,rgba(125,255,178,.035) 0 1px,transparent 1px 4px),rgba(2,8,5,.9)}
.cam-idle svg{width:76px;height:auto;color:var(--teal);opacity:.45}
.cam-idle p{margin:0;font-family:var(--mono);font-size:.72rem;letter-spacing:.14em}
.cam-hud{position:absolute;inset-inline:0;bottom:0;z-index:3;display:flex;justify-content:space-between;
  padding:.42rem .7rem;font-family:var(--mono);font-size:.6rem;letter-spacing:.12em;color:var(--teal);
  background:linear-gradient(0deg,rgba(0,0,0,.8),transparent)}
.cam-hud b{color:var(--blood);font-weight:400}
.onair-side{display:flex;flex-direction:column;gap:.9rem;min-width:0}
.onair-consent{margin:0;font-size:.8rem;line-height:1.7;color:var(--muted);
  border-inline-start:2px solid var(--sun);padding-inline-start:.7rem}
.onair-hint{margin:0;font-family:var(--mono);font-size:.68rem;letter-spacing:.06em;color:var(--teal);opacity:.75}
.onair-actions{display:flex;flex-wrap:wrap;gap:.55rem}
.onair-actions .btn{font-size:.8rem;padding:.7rem 1.15rem}
.onair-status{font-family:var(--mono);font-size:.76rem;letter-spacing:.06em;min-height:1.3em;margin:0;color:var(--muted)}
.onair-status.ok{color:var(--teal)}
.onair-status.err{color:#ff8f8f}
.onair-status[data-busy="1"]::after{content:"▌";animation:recBlink 1s steps(2) infinite;margin-inline-start:.2rem}
.onair-box .cam-input{display:flex;flex-direction:column;gap:.35rem}
.onair-box .cam-input label{font-size:.62rem}
.btn.live{background:rgba(255,77,77,.09);border-color:rgba(255,77,77,.5);color:#ffb1a9;box-shadow:none}
.btn.live:hover{background:rgba(255,77,77,.16);border-color:var(--blood);color:#ffd9d4}

/* responsive */
@media(max-width:1100px){
  .sys .signal{display:none}
  nav a{padding:.28rem .45rem}
}
@media(max-width:980px){
  .feed-body{grid-template-columns:1fr;padding:2rem 1.2rem 1.4rem;gap:1.6rem}
  .hero .subject{max-width:22rem;margin-inline:auto;order:0}
  .stats{margin-inline:1.2rem}
  .feed-ghost{width:56%;opacity:.04}
  .cam-shell{grid-template-columns:1fr}
}
@media(max-width:820px){
  .bar{flex-wrap:wrap;row-gap:.35rem;padding:.4rem 4vw;backdrop-filter:none}
  .bgart{background-image:linear-gradient(rgba(3,8,5,.86),rgba(3,8,5,.94)),url('/bg.jpg')}
  .satlink .sat{filter:drop-shadow(0 0 6px rgba(87,217,255,.6))}
  .sys{gap:.5rem;margin-inline-start:auto}
  .sys .tc,.sys .rec,.sys .signal{display:none}
  nav{position:fixed;inset-inline:0;top:var(--barh);flex-direction:column;align-items:stretch;gap:.35rem;
    padding:1rem 6vw;background:rgba(3,8,5,.985);border-bottom:1px solid var(--line);display:none;z-index:59}
  nav.open{display:flex}
  nav a{padding:.55rem .7rem;border:1px solid var(--line);background:rgba(125,255,178,.03)}
  .navtoggle{display:block}
  .stats{grid-template-columns:repeat(2,minmax(0,1fr))}
  .stats li:nth-child(2){border-inline-end:0}
  .stats li:nth-child(-n+2){border-bottom:1px solid var(--line)}
  .foot{grid-template-columns:1fr}
  .hero h1.wordmark{font-size:clamp(2.8rem,17vw,5rem)}
  .feed-top .sig{display:none}
  .ch-head .ch-rec{display:none}
}
@media(max-width:520px){
  body{font-size:16px}
  .feed-body{padding:1.5rem .9rem 1rem}
  .stats{margin-inline:.9rem}
  .kicker{font-size:.6rem;letter-spacing:.1em}
  .tagline{font-size:1.1rem}
  .hero .subject{max-width:100%}
  .contact-side{padding-inline:.9rem}
  .copy{font-size:.56rem}
  .coords{display:none}
}
@media(hover:none){
  .secret-card p{filter:none;opacity:1}
  .reticle{display:none}
}
"""

# ---------------- القوالب (HTML) ----------------
TEMPLATES = {
    "base.html": r"""<!DOCTYPE html>
<html lang="{{ lang }}" dir="{{ t.dir }}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}{{ t.name }} · {{ t.badge1 }}{% endblock %}</title>
  <meta name="description" content="{{ t.desc }}">
  <meta name="keywords" content="{{ t.keywords }}">
  {% block robots %}<meta name="robots" content="index, follow">{% endblock %}
  <link rel="canonical" href="{{ site_url }}{{ request.path }}">
  {% if google_verification %}<meta name="google-site-verification" content="{{ google_verification }}">{% endif %}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{{ t.name }}">
  <meta property="og:title" content="{{ self.title() }}">
  <meta property="og:description" content="{{ t.desc }}">
  <meta property="og:url" content="{{ site_url }}{{ request.path }}">
  <meta property="og:locale" content="{{ 'ar_MA' if lang == 'ar' else 'en_US' }}">
  <meta name="twitter:card" content="summary">
  <meta name="theme-color" content="#040806">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%91%BB%3C/text%3E%3C/svg%3E">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@700;900&family=Cinzel:wght@600&family=Share+Tech+Mono&family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Cairo:wght@700;900&family=Cinzel:wght@600&family=Share+Tech+Mono&family=Tajawal:wght@400;500;700;800&display=swap">
  <link rel="stylesheet" href="{{ url_for('style') }}">
  <script>
    (function () {
      document.documentElement.classList.add('js');
      var seen = false;
      try { seen = sessionStorage.getItem('ghosts_intro') === '1'; } catch (e) {}
      var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (seen || calm) { document.documentElement.classList.add('no-intro'); }
      else { document.documentElement.classList.add('intro-lock'); }
    })();
  </script>
</head>
<body>
  <div class="bgart" aria-hidden="true"></div>
  <div class="static" id="static" aria-hidden="true"><span>SIGNAL LOST</span></div>
  <div class="reticle" id="reticle" aria-hidden="true"><span></span></div>
  <div class="coords" id="coords" aria-hidden="true">X:0000 Y:0000</div>
  <svg width="0" height="0" style="position:absolute" aria-hidden="true">
    <symbol id="sghost" viewBox="0 0 100 120"><path d="M50 4C25 4 10 24 10 48v60c0 6 6 8 10 4l8-8 10 10c3 3 7 3 10 0l2-2 2 2c3 3 7 3 10 0l10-10 8 8c4 4 10 2 10-4V48C90 24 75 4 50 4zM34 46a7 9 0 110 .1zm32 0a7 9 0 110 .1zM50 70a9 12 0 110 .1z" fill-rule="evenodd"/></symbol>
  </svg>
  <div class="intro" id="intro" role="dialog" aria-modal="true" aria-label="{{ t.name }}">
    <svg width="0" height="0" style="position:absolute" aria-hidden="true">
      <symbol id="ighost" viewBox="0 0 100 120"><path d="M50 4C25 4 10 24 10 48v60c0 6 6 8 10 4l8-8 10 10c3 3 7 3 10 0l2-2 2 2c3 3 7 3 10 0l10-10 8 8c4 4 10 2 10-4V48C90 24 75 4 50 4zM34 46a7 9 0 110 .1zm32 0a7 9 0 110 .1zM50 70a9 12 0 110 .1z" fill-rule="evenodd"/></symbol>
    </svg>
    <canvas id="introFog" aria-hidden="true"></canvas>
    <div class="drift" aria-hidden="true">
      <svg viewBox="0 0 100 120"><use href="#ighost"/></svg>
      <svg viewBox="0 0 100 120"><use href="#ighost"/></svg>
      <svg viewBox="0 0 100 120"><use href="#ighost"/></svg>
    </div>
    <div class="secret" aria-hidden="true">
      <span style="top:22%;right:14%">اهرب</span>
      <span style="top:68%;right:58%">نراقبك</span>
      <span style="top:40%;right:80%">هو خلفك</span>
      <span style="top:82%;right:22%">لا تلتفت</span>
      <svg style="top:30%;right:44%" viewBox="0 0 100 120"><use href="#ighost"/></svg>
      <svg style="top:62%;right:8%;width:50px" viewBox="0 0 100 120"><use href="#ighost"/></svg>
      <svg style="top:12%;right:70%;width:40px" viewBox="0 0 100 120"><use href="#ighost"/></svg>
    </div>
    <div class="vignette" aria-hidden="true"></div>
    <div class="bolt" id="introBolt" aria-hidden="true"></div>
    <div class="pulse" aria-hidden="true"></div>
    <svg class="flash" id="introFlash" viewBox="0 0 100 120" aria-hidden="true"><use href="#ighost"/></svg>
    <div class="stage">
      <div class="eyes" aria-hidden="true"><i></i><i></i></div>
      <h1 id="introTitle" aria-label="GHOSTS"><span>G</span><span>H</span><span>O</span><span>S</span><span>T</span><span>S</span><b></b><b></b><b></b><b></b></h1>
      <div class="lines">
        {% for line in t.intro_lines %}<p>{{ line }}</p>{% endfor %}
      </div>
      <div class="whisper" id="introWhisper" aria-live="off"></div>
      <div class="iactions">
        <button class="btn" id="introEnter" type="button">{{ t.intro_enter }}</button>
        <a class="btn alt" href="{{ discord }}" target="_blank" rel="noopener noreferrer">{{ t.intro_join }}</a>
      </div>
      <div class="status" id="introStatus" aria-hidden="true"></div>
    </div>
    <div class="tools">
      <button id="introSound" type="button" aria-pressed="false">{{ t.intro_sound_on }}</button>
      <button id="introSkip" type="button">{{ t.intro_skip }}</button>
    </div>
  </div>
  <header class="bar">
    <a class="logo" href="{{ url_for('home') }}"><span class="boo" aria-hidden="true">👻</span>{{ t.name }}<span class="surv">//SURV</span></a>
    <button class="navtoggle" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav">☰</button>
    <nav id="nav">
      <a href="{{ url_for('home') }}"><b>CH-01</b>{{ t.home }}</a>
      <a href="{{ url_for('services') }}"><b>CH-02</b>{{ t.services_nav }}</a>
      <a href="{{ url_for('contact') }}"><b>CH-03</b>{{ t.contact_nav }}</a>
      <a href="{{ url_for('onair') }}"><b>CH-04</b>{{ t.onair_nav }}</a>
      <a class="langbtn" href="{{ url_for('set_lang', code=t.other) }}"><b>AUDIO</b>{{ t.lang_btn }}</a>
    </nav>
    <div class="sys">
      <span class="rec"><i aria-hidden="true"></i>REC</span>
      <span class="tc" id="timecode">00:00:00:00</span>
      <span class="signal" aria-hidden="true"><i></i><i></i><i></i><i></i></span>
      <button class="viewbtn" id="viewbtn" type="button" aria-pressed="false" title="Thermal view">THERMAL</button>
      <a class="discord" href="{{ discord }}" target="_blank" rel="noopener noreferrer" aria-label="{{ t.discord }}" title="{{ t.discord }}"><img src="{{ discord_logo }}" alt="" width="42" height="42" loading="lazy"></a>
    </div>
  </header>
  <main>{% block content %}{% endblock %}</main>
  <footer>
    <div class="foot">
      <div>
        <a class="logo" href="{{ url_for('home') }}"><span class="boo" aria-hidden="true">👻</span>{{ t.name }}</a>
        <p>{{ t.footer_note }}</p>
      </div>
      <div>
        <h4>{{ t.links_title }}</h4>
        <a href="{{ url_for('home') }}">{{ t.home }}</a>
        <a href="{{ url_for('services') }}">{{ t.services_nav }}</a>
        <a href="{{ url_for('contact') }}">{{ t.contact_nav }}</a>
      </div>
      <div>
        <h4>{{ t.join_title }}</h4>
        <a class="btn small" href="{{ discord }}" target="_blank" rel="noopener noreferrer">{{ t.join }}</a>
      </div>
    </div>
    <div class="copy">© {{ t.name }} · {{ t.footer_small }} · <a class="vault-link" href="{{ url_for('vault') }}" title="{{ t.vault_title }}" aria-label="{{ t.vault_title }}">✦</a></div>
  </footer>
  <script>
    (function () {
      var t = document.querySelector('.navtoggle'), n = document.getElementById('nav');
      var bar = document.querySelector('.bar');
      function syncBar() {
        if (bar) document.documentElement.style.setProperty('--barh', bar.offsetHeight + 'px');
      }
      syncBar();
      window.addEventListener('resize', syncBar);
      if (t && n) {
        t.addEventListener('click', function () {
          syncBar();
          var open = n.classList.toggle('open');
          t.setAttribute('aria-expanded', open ? 'true' : 'false');
        });
        n.addEventListener('click', function (e) {
          if (e.target.tagName === 'A') { n.classList.remove('open'); t.setAttribute('aria-expanded', 'false'); }
        });
      }
      var items = document.querySelectorAll('.reveal');
      if (!('IntersectionObserver' in window)) {
        items.forEach(function (el) { el.classList.add('in'); });
        return;
      }
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
        });
      }, { threshold: 0.12 });
      items.forEach(function (el) { io.observe(el); });
    })();
  </script>
  <script>
    (function () {
      var msg = {{ t.copy_warn|tojson }};
      var tip = null, timer = null;
      function toast() {
        if (!tip) {
          tip = document.createElement('div');
          tip.setAttribute('role', 'status');
          tip.style.cssText = 'position:fixed;left:50%;bottom:26px;transform:translate(-50%,20px);' +
            'z-index:9999;background:rgba(10,12,20,.95);color:#e9eef0;' +
            'border:1px solid rgba(159,214,230,.35);box-shadow:0 0 30px rgba(159,214,230,.18);' +
            'padding:10px 18px;border-radius:99px;font:500 14px/1.4 Tajawal,Tahoma,sans-serif;' +
            'opacity:0;transition:opacity .25s,transform .25s;pointer-events:none;text-align:center;' +
            'max-width:90vw';
          document.body.appendChild(tip);
        }
        tip.textContent = msg;
        requestAnimationFrame(function () {
          tip.style.opacity = '1';
          tip.style.transform = 'translate(-50%,0)';
        });
        clearTimeout(timer);
        timer = setTimeout(function () {
          tip.style.opacity = '0';
          tip.style.transform = 'translate(-50%,20px)';
        }, 1700);
      }
      // منع الكليك اليمين (قائمة المتصفح) — ماعدا فخانات الكتابة باش الناس تقدر تلصق
      document.addEventListener('contextmenu', function (e) {
        if (e.target.closest('input,textarea')) return;
        e.preventDefault();
        toast();
      });
      // منع سحب الصور
      document.addEventListener('dragstart', function (e) {
        if (e.target.closest('img')) e.preventDefault();
      });
    })();
  </script>
  <div class="whisper-site" id="siteWhisper" aria-live="off"></div>
  <script>
    (function () {
      var el = document.getElementById('siteWhisper');
      if (!el) return;
      var lines = {{ t.whispers|tojson }};
      if (!lines || !lines.length) return;
      var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
      var i = 0;
      function show() {
        el.textContent = lines[i++ % lines.length];
        el.classList.add('on');
        window.setTimeout(function () { el.classList.remove('on'); }, 4300);
        window.setTimeout(show, 13000 + Math.random() * 14000);
      }
      if (calm) { el.textContent = lines[0]; el.classList.add('on'); return; }
      window.setTimeout(show, 8000);
    })();
  </script>
  <script>
    (function () {
      /* live timecode */
      var tc = document.getElementById('timecode');
      var utc = document.getElementById('utcClock');
      if (tc || utc) {
        var p2 = function (n) { return (n < 10 ? '0' : '') + n; };
        window.setInterval(function () {
          if (document.hidden) return;
          var d = new Date();
          if (tc) tc.textContent = p2(d.getHours()) + ':' + p2(d.getMinutes()) + ':' + p2(d.getSeconds()) + ':' + p2(Math.floor(d.getMilliseconds() / 10));
          if (utc) utc.textContent = 'UTC ' + p2(d.getUTCHours()) + ':' + p2(d.getUTCMinutes()) + ':' + p2(d.getUTCSeconds());
        }, 180);
      }

      /* thermal view */
      var vb = document.getElementById('viewbtn');
      var thermal = false;
      try { thermal = localStorage.getItem('ghosts_thermal') === '1'; } catch (e) {}
      function paintView() {
        document.body.classList.toggle('thermal', thermal);
        if (vb) {
          vb.setAttribute('aria-pressed', thermal ? 'true' : 'false');
          vb.textContent = thermal ? 'RAW' : 'THERMAL';
        }
      }
      if (vb) {
        vb.addEventListener('click', function () {
          thermal = !thermal;
          try { localStorage.setItem('ghosts_thermal', thermal ? '1' : '0'); } catch (e) {}
          paintView();
        });
      }
      paintView();

      /* the feed is watching you back: subject id + zone */
      var sid = document.getElementById('subjectId');
      if (sid) {
        var v = null;
        try { v = localStorage.getItem('ghosts_subject'); } catch (e) {}
        if (!v) {
          v = String(1000 + Math.floor(Math.random() * 9000));
          try { localStorage.setItem('ghosts_subject', v); } catch (e) {}
        }
        sid.textContent = v;
      }
      var zl = document.getElementById('zoneLine');
      if (zl) {
        try {
          var tz = (Intl.DateTimeFormat().resolvedOptions().timeZone || 'unknown');
          var off = -new Date().getTimezoneOffset() / 60;
          zl.textContent = 'ZONE ' + tz.toUpperCase() + ' / UTC' + (off >= 0 ? '+' : '') + off;
        } catch (e) {}
      }

      /* targeting reticle + coordinates */
      var ret = document.getElementById('reticle'), co = document.getElementById('coords');
      var fine = window.matchMedia && window.matchMedia('(pointer:fine)').matches;
      var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (ret && fine && !calm) {
        var rx = 0, ry = 0, rraf = null;
        document.addEventListener('mousemove', function (e) {
          rx = e.clientX; ry = e.clientY;
          if (rraf) return;
          rraf = window.requestAnimationFrame(function () {
            rraf = null;
            ret.style.transform = 'translate3d(' + rx + 'px,' + ry + 'px,0)';
            ret.classList.add('on');
            if (co) co.textContent = 'X:' + String(rx).padStart(4, '0') + ' Y:' + String(ry).padStart(4, '0');
          });
        }, { passive: true });
        document.addEventListener('mouseleave', function () { ret.classList.remove('on'); });
      }

      /* rare signal loss */
      if (!calm) {
        var glitch = function () {
          if (document.documentElement.classList.contains('intro-lock')) {
            window.setTimeout(glitch, 12000);
            return;
          }
          document.body.classList.add('signal-lost');
          window.setTimeout(function () { document.body.classList.remove('signal-lost'); }, 950);
          window.setTimeout(glitch, 45000 + Math.random() * 45000);
        };
        window.setTimeout(glitch, 50000 + Math.random() * 30000);
      }
    })();
  </script>
  <button class="soundbtn" id="soundbtn" type="button" data-state="ready" aria-pressed="false" aria-label="{{ t.sound_on }}" title="{{ t.sound_on }}"><span aria-hidden="true">🔈</span></button>
  <script>
    (function () {
      var b = document.getElementById('soundbtn');
      if (!b) return;
      var icon = b.querySelector('span');
      var labelOn = {{ t.sound_on|tojson }}, labelOff = {{ t.sound_off|tojson }};
      var want = localStorage.getItem('bgm') !== 'off';
      var ac = null, master = null, started = false;

      function paint(state) {
        b.dataset.state = state;
        var on = state === 'playing';
        icon.textContent = on ? '🔊' : (state === 'muted' ? '🔇' : '🔈');
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
        b.setAttribute('aria-label', on ? labelOff : labelOn);
        b.setAttribute('title', on ? labelOff : labelOn);
      }

      // صوت خفيف فالخلفية: درون هادي + هوا ناعم (بلا ملفات صوتية)
      function build() {
        var AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return false;
        ac = new AC();
        master = ac.createGain();
        master.gain.value = 0.0001;
        master.connect(ac.destination);

        [55, 82.4, 110, 164.8].forEach(function (f, i) {
          var o = ac.createOscillator(), g = ac.createGain(), lp = ac.createBiquadFilter();
          o.type = i === 1 ? 'triangle' : 'sine';
          o.frequency.value = f;
          o.detune.value = (i - 1.5) * 3;
          g.gain.value = [0.055, 0.03, 0.022, 0.008][i];
          lp.type = 'lowpass';
          lp.frequency.value = 320;
          lp.Q.value = 0.4;
          o.connect(lp); lp.connect(g); g.connect(master);
          o.start();
        });

        var len = Math.floor(ac.sampleRate * 6);
        var buf = ac.createBuffer(1, len, ac.sampleRate);
        var d = buf.getChannelData(0), last = 0;
        for (var i = 0; i < len; i++) {
          var white = Math.random() * 2 - 1;
          last = (last + 0.02 * white) / 1.02;
          d[i] = last * 3.2;
        }
        var noise = ac.createBufferSource();
        noise.buffer = buf;
        noise.loop = true;
        var bp = ac.createBiquadFilter();
        bp.type = 'bandpass';
        bp.frequency.value = 380;
        bp.Q.value = 0.5;
        var ng = ac.createGain();
        ng.gain.value = 0.03;
        var lfo = ac.createOscillator(), lg = ac.createGain();
        lfo.frequency.value = 0.06;
        lg.gain.value = 0.012;
        lfo.connect(lg); lg.connect(ng.gain);
        noise.connect(bp); bp.connect(ng); ng.connect(master);
        noise.start(); lfo.start();
        return true;
      }

      function fade(to, sec) {
        if (!master || !ac) return;
        var t = ac.currentTime;
        master.gain.cancelScheduledValues(t);
        master.gain.setValueAtTime(Math.max(master.gain.value, 0.0001), t);
        master.gain.exponentialRampToValueAtTime(Math.max(to, 0.0001), t + sec);
      }

      function start() {
        if (started) {
          if (ac && ac.state === 'suspended') ac.resume();
          return;
        }
        if (!ac && !build()) return;
        if (ac.state === 'suspended') {
          var p = ac.resume();
          if (p && p.catch) p.catch(function () {});
        }
        started = true;
        want = true;
        fade(0.45, 3.5);
        paint('playing');
      }

      function pause() {
        want = false;
        started = false;
        try { localStorage.setItem('bgm', 'off'); } catch (e) {}
        fade(0.0001, 0.8);
        paint('muted');
      }

      window.__bgmStart = function () {
        try { localStorage.setItem('bgm', 'on'); } catch (e) {}
        start();
      };
      window.__bgmPause = pause;
      window.__bgmInfo = function () {
        return { state: ac ? ac.state : null, gain: master ? master.gain.value : 0, started: started, want: want };
      };

      b.addEventListener('click', function () {
        if (want) { pause(); }
        else {
          try { localStorage.setItem('bgm', 'on'); } catch (e) {}
          start();
        }
      });

      paint(want ? 'ready' : 'muted');

      // أي تفاعل من بعد كيعاود يشغل الصوت إلا كان المتصفح علقو
      ['pointerdown', 'keydown', 'touchstart'].forEach(function (ev) {
        document.addEventListener(ev, function () {
          if (want && ac && ac.state === 'suspended') {
            var p = ac.resume();
            if (p && p.catch) p.catch(function () {});
          }
        }, { passive: true });
      });

      if (want) {
        // المتصفح كيمنع الصوت قبل أول تفاعل — كنبداوه من أول كليك/لمسة
        var kick = function () {
          ['pointerdown', 'keydown', 'touchstart'].forEach(function (ev) {
            document.removeEventListener(ev, kick);
          });
          if (want && !started && !document.getElementById('intro')) start();
        };
        ['pointerdown', 'keydown', 'touchstart'].forEach(function (ev) {
          document.addEventListener(ev, kick, { passive: true });
        });
      }
    })();
  </script>
  <script>
    (function () {
      var el = document.getElementById('intro');
      if (!el || document.documentElement.classList.contains('no-intro')) return;
      var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (reduce) return;

      var title = document.getElementById('introTitle');
      var fog = document.getElementById('introFog');
      var snd = document.getElementById('introSound');
      var skip = document.getElementById('introSkip');
      var enter = document.getElementById('introEnter');
      var bolt = document.getElementById('introBolt');
      var flash = document.getElementById('introFlash');
      var wEl = document.getElementById('introWhisper');
      var st = document.getElementById('introStatus');
      var closed = false, timers = [];

      function later(fn, ms) { timers.push(window.setTimeout(fn, ms)); }
      function every(fn, ms) { timers.push(window.setInterval(fn, ms)); }

      var t0 = document.title;
      var keyHandler;

      function close() {
        if (closed) return;
        closed = true;
        timers.forEach(function (id) { clearTimeout(id); clearInterval(id); });
        timers = [];
        document.title = t0;
        el.classList.add('out');
        document.documentElement.classList.remove('intro-lock');
        try { sessionStorage.setItem('ghosts_intro', '1'); } catch (e) {}
        if (keyHandler) document.removeEventListener('keydown', keyHandler);
        if (ac && master) {
          try { master.gain.linearRampToValueAtTime(0, ac.currentTime + .5); } catch (e) {}
          window.setTimeout(function () { try { ac.close(); } catch (e) {} }, 700);
        }
        if (window.__bgmStart) {
          try { if (localStorage.getItem('bgm') !== 'off') window.__bgmStart(); } catch (e) {}
        }
        window.setTimeout(function () {
          if (el.parentNode) el.parentNode.removeChild(el);
        }, 800);
      }

      /* ---------- fog + dust + cursor sparks ---------- */
      var c = fog, x = c.getContext('2d'), W = 0, H = 0, blobs = [], dust = [], sparks = [];
      function size() {
        var d = Math.min(window.devicePixelRatio || 1, 1.25);
        W = c.width = Math.floor(innerWidth * d);
        H = c.height = Math.floor(innerHeight * d);
      }
      size();
      window.addEventListener('resize', size);
      var i;
      for (i = 0; i < 7; i++) blobs.push({
        x: Math.random(), y: Math.random(), r: .18 + Math.random() * .25,
        vx: (Math.random() - .5) * .00018, vy: (Math.random() - .5) * .00008,
        a: .035 + Math.random() * .05
      });
      for (i = 0; i < 35; i++) dust.push({
        x: Math.random(), y: Math.random(), s: .6 + Math.random() * 1.8,
        v: .00006 + Math.random() * .00022, w: Math.random() * 6.28, a: .15 + Math.random() * .4
      });
      var lastDraw = 0;
      /* نجمة ضباب مرسومة مرة وحدة بدل ما نعاودو التدرّج فكل إطار */
      var blobSprite = document.createElement('canvas');
      blobSprite.width = blobSprite.height = 128;
      (function () {
        var bx = blobSprite.getContext('2d');
        var bg = bx.createRadialGradient(64, 64, 0, 64, 64, 64);
        bg.addColorStop(0, 'rgba(170,200,215,1)');
        bg.addColorStop(1, 'rgba(170,200,215,0)');
        bx.fillStyle = bg; bx.fillRect(0, 0, 128, 128);
      })();
      function draw(ts) {
        if (closed) return;
        if (ts && ts - lastDraw < 33) { requestAnimationFrame(draw); return; }
        lastDraw = ts || 0;
        x.clearRect(0, 0, W, H);
        blobs.forEach(function (b) {
          b.x += b.vx; b.y += b.vy;
          if (b.x < -.3) b.x = 1.3; if (b.x > 1.3) b.x = -.3;
          if (b.y < -.3) b.y = 1.3; if (b.y > 1.3) b.y = -.3;
          var px = b.x * W, py = b.y * H, r = b.r * Math.max(W, H);
          x.globalAlpha = b.a;
          x.drawImage(blobSprite, px - r, py - r, r * 2, r * 2);
          x.globalAlpha = 1;
        });
        dust.forEach(function (p) {
          p.y -= p.v; p.w += .01; p.x += Math.sin(p.w) * .0003;
          if (p.y < -.02) { p.y = 1.02; p.x = Math.random(); }
          x.beginPath(); x.arc(p.x * W, p.y * H, p.s * (W / 1400 + .6), 0, 6.283);
          x.fillStyle = 'rgba(220,235,242,' + p.a * .5 + ')'; x.fill();
        });
        var k = W / innerWidth;
        for (var q = sparks.length - 1; q >= 0; q--) {
          var sp = sparks[q]; sp.l -= .02; sp.x += sp.vx; sp.y += sp.vy;
          if (sp.l <= 0) { sparks.splice(q, 1); continue; }
          x.beginPath(); x.arc(sp.x * k, sp.y * k, sp.s * k, 0, 6.283);
          x.fillStyle = 'rgba(159,214,230,' + sp.l * .7 + ')';
          x.fill();
        }
        requestAnimationFrame(draw);
      }
      requestAnimationFrame(draw);

      /* ---------- flashlight follows mouse / finger ---------- */
      var mx = 0, my = 0, mraf = null;
      function move(e) {
        var t = e.touches ? e.touches[0] : e;
        mx = t.clientX; my = t.clientY;
        if (sparks.length < 40 && Math.random() < .5) sparks.push({
          x: t.clientX, y: t.clientY, vx: (Math.random() - .5) * .8,
          vy: -Math.random() * .8 - .2, s: 1 + Math.random() * 2, l: 1
        });
        if (mraf) return;
        mraf = window.requestAnimationFrame(function () {
          mraf = null;
          el.style.setProperty('--mx', mx + 'px');
          el.style.setProperty('--my', my + 'px');
        });
      }
      el.style.setProperty('--mx', '-300px');
      el.style.setProperty('--my', '-300px');
      window.addEventListener('mousemove', move);
      window.addEventListener('touchmove', move, { passive: true });
      window.addEventListener('touchstart', move, { passive: true });

      /* ---------- title flicker + glitch ---------- */
      later(function () { title.classList.add('flick'); }, 6800);
      function glitch() {
        title.classList.remove('glitch'); void title.offsetWidth; title.classList.add('glitch');
        window.setTimeout(function () { title.classList.remove('glitch'); }, 400);
      }

      /* ---------- whispers ---------- */
      var W_LINES = {{ t.intro_whisper|tojson }};
      var wi = 0;
      function whisper() {
        if (closed || !W_LINES.length) return;
        wEl.textContent = W_LINES[wi++ % W_LINES.length];
        wEl.classList.add('on');
        window.setTimeout(function () { wEl.classList.remove('on'); }, 2800);
      }
      later(function () { whisper(); every(whisper, 6000); }, 9600);

      /* ---------- generated sound (no files) ---------- */
      var ac = null, master = null, soundOn = false;
      function noiseBuf(sec) {
        var b = ac.createBuffer(1, ac.sampleRate * sec, ac.sampleRate), d = b.getChannelData(0);
        for (var n = 0; n < d.length; n++) d[n] = Math.random() * 2 - 1;
        return b;
      }
      function startAudio() {
        var AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return;
        ac = new AC();
        master = ac.createGain();
        master.gain.value = 0;
        master.connect(ac.destination);
        [55, 58.3, 82.4].forEach(function (f, n) {
          var o = ac.createOscillator(), g = ac.createGain(), lp = ac.createBiquadFilter();
          o.type = n === 2 ? 'triangle' : 'sine';
          o.frequency.value = f;
          g.gain.value = n === 2 ? .05 : .16;
          lp.type = 'lowpass'; lp.frequency.value = 220;
          o.connect(lp); lp.connect(g); g.connect(master); o.start();
        });
        var nb = ac.createBufferSource(); nb.buffer = noiseBuf(4); nb.loop = true;
        var bp = ac.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 420; bp.Q.value = .6;
        var ng = ac.createGain(); ng.gain.value = .05;
        var lfo = ac.createOscillator(), lg = ac.createGain();
        lfo.frequency.value = .12; lg.gain.value = .04;
        lfo.connect(lg); lg.connect(ng.gain); lfo.start();
        nb.connect(bp); bp.connect(ng); ng.connect(master); nb.start();
      }
      function thunder() {
        if (!soundOn || !ac) return;
        var s = ac.createBufferSource(); s.buffer = noiseBuf(3);
        var lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 160;
        var g = ac.createGain();
        g.gain.setValueAtTime(.0001, ac.currentTime + .15);
        g.gain.exponentialRampToValueAtTime(.9, ac.currentTime + .4);
        g.gain.exponentialRampToValueAtTime(.0001, ac.currentTime + 3);
        s.connect(lp); lp.connect(g); g.connect(ac.destination); s.start();
      }
      function thump() {
        if (!soundOn || !ac) return;
        [0, .28].forEach(function (d, n) {
          var o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + d;
          o.type = 'sine';
          o.frequency.setValueAtTime(70, t);
          o.frequency.exponentialRampToValueAtTime(38, t + .2);
          g.gain.setValueAtTime(.0001, t);
          g.gain.exponentialRampToValueAtTime(n ? .5 : .8, t + .03);
          g.gain.exponentialRampToValueAtTime(.0001, t + .25);
          o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + .3);
        });
      }
      if (snd) snd.addEventListener('click', function () {
        if (!ac) startAudio();
        if (!ac) return;
        if (ac.state === 'suspended') ac.resume();
        soundOn = !soundOn;
        master.gain.cancelScheduledValues(ac.currentTime);
        master.gain.linearRampToValueAtTime(soundOn ? .5 : 0, ac.currentTime + 1.5);
        snd.textContent = soundOn ? {{ t.intro_sound_off|tojson }} : {{ t.intro_sound_on|tojson }};
        snd.setAttribute('aria-pressed', soundOn ? 'true' : 'false');
      });

      /* ---------- lightning ---------- */
      function strike() {
        if (closed) return;
        bolt.classList.remove('go'); void bolt.offsetWidth; bolt.classList.add('go');
        glitch();
        later(thunder, 500);
      }
      function schedule() {
        later(function () { strike(); schedule(); }, 9000 + Math.random() * 10000);
      }
      later(schedule, 7000);
      every(function () { if (Math.random() < .35) glitch(); }, 5000);

      /* ---------- heartbeat ---------- */
      later(function () { every(thump, 1800); }, 6000);

      /* ---------- terminal status + soul counter ---------- */
      var SOULS = 13;
      var msg = '> connecting to GHOSTS... souls online: ', ci = 0;
      function typeIt() {
        if (closed) return;
        if (ci <= msg.length) {
          st.textContent = msg.slice(0, ci++) + '_';
          later(typeIt, 55);
        } else {
          var n = 0;
          (function cnt() {
            if (closed) return;
            st.innerHTML = msg + '<em>' + n + '</em>';
            if (n < SOULS) { n++; later(cnt, 120); }
          })();
        }
      }
      later(typeIt, 9800);

      /* ---------- click = a ghost rises ---------- */
      el.addEventListener('click', function (e) {
        if (e.target.closest('a,button')) return;
        var s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        s.setAttribute('viewBox', '0 0 100 120');
        s.setAttribute('class', 'rise');
        s.style.left = e.clientX + 'px';
        s.style.top = e.clientY + 'px';
        s.innerHTML = '<use href="#ighost"/>';
        el.appendChild(s);
        window.setTimeout(function () { if (s.parentNode) s.parentNode.removeChild(s); }, 2700);
      });

      /* ---------- rare ghost flash ---------- */
      function flashGhost() {
        if (closed) return;
        flash.classList.remove('go'); void flash.offsetWidth; flash.classList.add('go');
        glitch(); thunder();
      }
      (function nxt() {
        later(function () { flashGhost(); nxt(); }, 25000 + Math.random() * 25000);
      })();

      /* ---------- tab title ---------- */
      document.addEventListener('visibilitychange', function () {
        if (!closed) document.title = document.hidden ? 'لا تذهب… 👻' : t0;
      });

      /* ---------- skip: reveal everything ---------- */
      if (skip) skip.addEventListener('click', function () {
        var s = document.createElement('style');
        s.textContent = '.intro h1 span,.intro .lines p,.intro .iactions,.intro .status{animation:none!important;opacity:1!important;filter:none!important;transform:none!important}.intro .eyes{display:none}';
        document.head.appendChild(s);
        this.style.display = 'none';
      });

      /* ---------- controls ---------- */
      if (enter) enter.addEventListener('click', close);
      if (skip) skip.addEventListener('click', function (e) { e.stopPropagation(); });
      keyHandler = function (e) {
        if (e.key === 'Escape' || e.key === 'Enter') close();
      };
      document.addEventListener('keydown', keyHandler);
      later(close, 45000);
    })();
  </script>
</body>
</html>""",
    "index.html": r"""{% extends "base.html" %}
{% set ideo = ["🎧", "🧩", "🎮", "📚", "👑"] %}
{% set sico = ["🛠️", "🎓", "💬"] %}
{% block content %}
<section class="hero">
  <div class="feed-frame">
    <div class="feed-top">
      <span class="cam">CAM-01</span>
      <span>LOBBY // GHOSTS</span>
      <span class="sig">SIGNAL 87%</span>
      <span class="live"><i aria-hidden="true"></i>LIVE</span>
    </div>
    <div class="feed-body">
      <div class="feed-main">
        <p class="kicker">UNSCHEDULED TRANSMISSION // 13 SOULS ONLINE</p>
        <h1 class="wordmark" data-text="GHOSTS">GHOSTS</h1>
        <p class="tagline">{{ t.tagline }}</p>
        <p class="lead">{{ t.hero_p }}</p>
        <div class="actions">
          <a class="btn" href="{{ discord }}" target="_blank" rel="noopener noreferrer">{{ t.hero_join }} ↗</a>
          <a class="btn live" href="{{ url_for('onair') }}">📷 {{ t.onair_btn }}</a>
          <a class="btn ghost" href="{{ url_for('contact') }}">{{ t.cta_btn }}</a>
        </div>
        <div class="chips">
          <span class="chip"><b>◉</b> {{ t.badge1 }}</span>
          <span class="chip"><b>⌁</b> {{ t.badge2 }}</span>
          <span class="chip chip-soul"><i aria-hidden="true"></i> {{ t.souls_online }}: 13</span>
        </div>
      </div>
      {% set tag = "a" if owner_link else "aside" %}
      <div class="feed-side">
      <{{ tag }} class="owner subject"{% if owner_link %} href="{{ owner_link }}" target="_blank" rel="noopener noreferrer" aria-label="R.AMI"{% endif %}>
        <span class="subj">SUBJECT-00 // CLEARANCE A</span>
        <div class="crown" aria-hidden="true">◉</div>
        <div class="avatar"><img src="{{ avatar }}" alt="R.AMI" width="102" height="102"></div>
        <h3 class="oname">R.AMI</h3>
        <div class="orn" aria-hidden="true"><i></i><b>◆</b><i></i></div>
        <p class="orole">{{ t.owner_role }}</p>
      </{{ tag }}>
      <div class="satlink" aria-hidden="true">
        <div class="orbit"></div>
        <div class="globe">
          <svg class="map" viewBox="0 0 400 200" preserveAspectRatio="none">
            <defs>
              <g id="land">
                <path d="M30 30c10-7 24-6 31 1 5 5 3 11 9 15 6 4 4 11-2 15-7 5-15 4-21 10-5 5-13 3-15-3-2-5 2-9-1-14-4-5-10-9-9-15 1-5 4-8 8-9z"/>
                <path d="M52 100c7-3 13 1 13 8 0 5-4 8-4 13 0 7-4 13-9 15-5 1-9-3-9-9 0-5 4-8 4-14 0-5 2-10 5-13z"/>
                <path d="M96 28c8-4 17-4 22 1 4 4 9 3 13 6 3 3 1 7-4 8-5 1-9-1-13 1-4 3-10 2-14 0-5-2-8-6-8-10 0-3 2-5 4-6z"/>
                <path d="M108 50c9-4 18 0 20 7 2 6-2 10-5 14-3 5-2 11-7 14-4 3-10 1-11-4-1-4 2-8 0-12-2-5-7-8-6-12 1-3 5-5 9-7z"/>
                <path d="M130 32c13-9 33-9 44 0 7 5 14 5 18 10 3 4 0 9-6 10-8 2-15-1-22 1-7 3-14 1-21-1-8-2-14-7-16-12-1-3 0-6 3-8z"/>
                <path d="M156 58c5-2 10 1 10 6 0 4-3 7-4 11-1 4-5 6-7 3-2-3 0-8-2-11-2-4 0-7 3-9z"/>
                <path d="M152 118c9-4 17 2 16 9-1 6-8 9-14 7-5-2-7-7-6-11 1-2 2-4 4-5z"/>
                <path d="M66 6c9-4 18 0 20 6 2 5-3 8-9 8-7 0-13-4-14-8-1-3 1-5 3-6z"/>
                <circle cx="128" cy="96" r="2.4"/>
                <circle cx="136" cy="100" r="1.6"/>
              </g>
            </defs>
            <use href="#land"/>
            <use href="#land" x="200"/>
          </svg>
          <span class="globe-grid"></span>
        </div>
        <span class="sat">
          <svg viewBox="0 0 64 44">
            <g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
              <rect x="23" y="15" width="18" height="13" rx="2"/>
              <rect x="5" y="17" width="13" height="9" rx="1"/>
              <rect x="46" y="17" width="13" height="9" rx="1"/>
              <path d="M18 21.5h5M41 21.5h5M32 15V7M27 7h10M32 28v7"/>
            </g>
            <circle cx="32" cy="21.5" r="2" fill="currentColor"/>
          </svg>
        </span>
        <div class="sat-meta"><span>SAT-LINK</span><i id="utcClock">UTC --:--</i></div>
      </div>
      </div>
    </div>
    <ul class="stats">
      {% for s in t.stats %}
      <li><strong>{{ s.n }}</strong><span>{{ s.t }}</span></li>
      {% endfor %}
    </ul>
    <div class="feed-foot">
      <span>FRAME 0013</span>
      <span>FPS 13</span>
      <span>SUBJ-<b id="subjectId">0000</b></span>
      <span class="zone" id="zoneLine">ZONE —</span>
      <span class="warn">DO NOT DISTRIBUTE</span>
    </div>
    <svg class="feed-ghost" viewBox="0 0 100 120" aria-hidden="true"><use href="#sghost"/></svg>
  </div>
</section>

<section class="section reveal" id="about">
  <div class="ch-head"><span class="ch">FEED-02</span><h2 class="sec-title">{{ t.about_title }}</h2><span class="ch-rec">● REC</span></div>
  <p class="sec-lead">{{ t.about_text }}</p>
  <div class="features">
    {% for i in t.ideas %}
    <article class="card">
      <div class="ico" aria-hidden="true">{{ ideo[loop.index0 % 5] }}</div>
      <h3>{{ i.title }}</h3>
      <p>{{ i.text }}</p>
    </article>
    {% endfor %}
  </div>
</section>

<section class="section reveal" id="feed-03">
  <div class="ch-head"><span class="ch">FEED-03</span><h2 class="sec-title">{{ t.services_title }}</h2><span class="ch-rec">● REC</span></div>
  <div class="features">
    {% for s in t.services %}
    <article class="card">
      <div class="ico" aria-hidden="true">{{ sico[loop.index0 % 3] }}</div>
      <h3>{{ s.title }}</h3>
      <p>{{ s.text }}</p>
    </article>
    {% endfor %}
  </div>
</section>

<section class="section secrets reveal" id="secrets">
  <div class="ch-head"><span class="ch">ANOMALY-13</span><h2 class="sec-title">{{ t.secrets_title }}</h2><span class="ch-rec">CLASSIFIED</span></div>
  <p class="sec-lead">{{ t.secrets_lead }}</p>
  <div class="features secret-grid">
    {% for s in t.secrets %}
    <article class="card secret-card">
      <div class="ico" aria-hidden="true">{{ s.icon }}</div>
      <h3>{{ s.title }}</h3>
      <p>{{ s.text }}</p>
      <span class="sigil" aria-hidden="true">✦</span>
    </article>
    {% endfor %}
  </div>
  <div class="secret-door">
    <p class="soul-line">👁️ {{ t.soul_line }} <b>13</b></p>
    <p class="secret-hint">{{ t.secrets_hint }}</p>
    <a class="btn ghost" href="{{ url_for('vault') }}">🚪 {{ t.secrets_btn }}</a>
  </div>
</section>

<section class="cta reveal">
  <p class="kicker">EMERGENCY BROADCAST // ALL CHANNELS</p>
  <h2>{{ t.cta_title }}</h2>
  <p>{{ t.cta_text }}</p>
  <a class="btn" href="{{ url_for('contact') }}">{{ t.cta_btn }}</a>
</section>
{% endblock %}""",
    "services.html": r"""{% extends "base.html" %}
{% set sico = ["🛠️", "🎓", "💬"] %}
{% block title %}{{ t.services_title }} · {{ t.name }}{% endblock %}
{% block content %}
<section class="page">
  <div class="ch-head"><span class="ch">CH-02</span><h1>{{ t.services_title }}</h1><span class="ch-rec">● REC</span></div>
  <p class="sec-lead">{{ t.services_lead }}</p>
  <div class="features">
    {% for s in t.services %}
    <article class="card">
      <div class="ico" aria-hidden="true">{{ sico[loop.index0 % 3] }}</div>
      <h3>{{ s.title }}</h3>
      <p>{{ s.text }}</p>
    </article>
    {% endfor %}
  </div>
  <div class="cta" style="margin-top:2.5rem">
    <p class="kicker">EMERGENCY BROADCAST // ALL CHANNELS</p>
    <h2>{{ t.cta_title }}</h2>
    <p>{{ t.cta_text }}</p>
    <a class="btn" href="{{ url_for('contact') }}">{{ t.cta_btn }}</a>
  </div>
</section>
{% endblock %}""",
    "contact.html": r"""{% extends "base.html" %}
{% block title %}{{ t.contact_title }} · {{ t.name }}{% endblock %}
{% block content %}
<section class="page">
  <div class="contact-grid">
    <div class="contact-main">
      <div class="ch-head"><span class="ch">CH-03</span><h1>{{ t.contact_title }}</h1><span class="ch-rec">● REC</span></div>
      <p class="sec-lead">{{ t.contact_lead }}</p>
      <p class="kicker">TRANSMISSION CONSOLE // ENCRYPTED</p>
      {% with msgs = get_flashed_messages(with_categories=true) %}
        {% for cat, m in msgs %}<p class="flash {{ cat }}">{{ m }}</p>{% endfor %}
      {% endwith %}
      <form method="post" autocomplete="off">
        <input type="hidden" name="csrf" value="{{ csrf_token }}">
        <div class="hp" aria-hidden="true">
          <label>Website <input name="website" tabindex="-1" autocomplete="off"></label>
        </div>
        <label>{{ t.f_name }} <input name="name" required autocomplete="name" maxlength="80"></label>
        <label>{{ t.f_message }} <textarea name="message" rows="5" required maxlength="1500"></textarea></label>
        <button class="btn" type="submit">{{ t.send }}</button>
      </form>
      <p class="contact-note">💬 {{ t.discord }} — <a href="{{ discord }}" target="_blank" rel="noopener noreferrer">{{ t.join }}</a></p>
    </div>
    <aside class="contact-side reveal">
      <p class="kicker">OPERATORS // CLEARANCE</p>
      <h2 class="sec-title">{{ t.team_title }}</h2>
      <p class="side-lead">{{ t.team_note }}</p>
      {% set gtag = "a" if ghost_link else "div" %}
      <{{ gtag }} class="owner admin"{% if ghost_link %} href="{{ ghost_link }}" target="_blank" rel="noopener noreferrer" aria-label="Ghost — Discord"{% endif %}>
        <span class="subj">OPERATOR-01 // GHOST</span>
        <div class="crown" aria-hidden="true">◉</div>
        <div class="avatar"><img src="{{ ghost_avatar }}" alt="Ghost" width="102" height="102" loading="lazy"></div>
        <h3 class="oname">Ghost</h3>
        <div class="orn" aria-hidden="true"><i></i><b>◆</b><i></i></div>
        <p class="orole">{{ t.admin_role }}</p>
      </{{ gtag }}>
      {% set atag = "a" if admin_link else "div" %}
      <{{ atag }} class="owner admin"{% if admin_link %} href="{{ admin_link }}" target="_blank" rel="noopener noreferrer" aria-label="King VON — Discord"{% endif %}>
        <span class="subj">OPERATOR-02 // KING VON</span>
        <div class="crown" aria-hidden="true">◉</div>
        <div class="avatar"><img src="{{ admin_avatar }}" alt="King VON" width="102" height="102" loading="lazy"></div>
        <h3 class="oname">King VON</h3>
        <div class="orn" aria-hidden="true"><i></i><b>◆</b><i></i></div>
        <p class="orole">{{ t.admin_role }}</p>
      </{{ atag }}>
    </aside>
  </div>
</section>
{% endblock %}""",
    "vault.html": r"""{% extends "base.html" %}
{% block title %}{{ t.vault_title }} · {{ t.name }}{% endblock %}
{% block robots %}<meta name="robots" content="noindex, nofollow">{% endblock %}
{% block content %}
<section class="page vault">
  <div class="vault-box">
    <div class="feed-top">
      <span class="cam">CH-13</span>
      <span>ROOM 13 // RESTRICTED</span>
      {% if unlocked %}<span class="sig">SIGNAL RESTORED</span><span class="live"><i aria-hidden="true"></i>LIVE</span>
      {% else %}<span class="sig">NO SIGNAL</span><span class="live"><i aria-hidden="true"></i>OFFLINE</span>{% endif %}
    </div>
    {% if unlocked %}
    <div class="vault-open">
      <div class="vault-eye" aria-hidden="true">👁️</div>
      <h2>{{ t.vault_ok_title }}</h2>
      <p class="vault-hi">{{ t.vault_unlocked_hi }} <b>{{ vault_name }}</b></p>
      <p>{{ t.vault_ok_text }}</p>
      <p class="vault-role">🎖️ {{ t.vault_role_note }}</p>
      <a class="btn" href="{{ discord }}" target="_blank" rel="noopener noreferrer">{{ t.join }} ↗</a>
      <br>
      <a class="vault-back" href="{{ url_for('home') }}">← {{ t.vault_back }}</a>
    </div>
    {% else %}
    <div class="vault-sigil" aria-hidden="true">🚪</div>
    <h1>{{ t.vault_title }}</h1>
    <p class="sec-lead">{{ t.vault_lead }}</p>
    {% with msgs = get_flashed_messages(with_categories=true) %}
      {% for cat, m in msgs %}<p class="flash {{ cat }}">{{ m }}</p>{% endfor %}
    {% endwith %}
    <form class="vault-form" method="post" autocomplete="off">
      <input type="hidden" name="csrf" value="{{ csrf_token }}">
      <label>{{ t.vault_name }}
        <input name="name" required maxlength="80" placeholder="{{ t.vault_name_ph }}" autocomplete="nickname" spellcheck="false" value="{{ try_name }}">
      </label>
      <label>{{ t.vault_label }}
        <input name="code" required maxlength="40" placeholder="{{ t.vault_ph }}" autocomplete="off" autocapitalize="characters" spellcheck="false">
      </label>
      <button class="btn" type="submit">🔓 {{ t.vault_btn }}</button>
    </form>
    <a class="vault-back" href="{{ url_for('home') }}">← {{ t.vault_back }}</a>
    {% endif %}
  </div>
</section>
{% endblock %}""",
    "onair.html": r"""{% extends "base.html" %}
{% block title %}{{ t.onair_title }} · {{ t.name }}{% endblock %}
{% block content %}
<section class="page onair">
  <div class="ch-head"><span class="ch">CH-04</span><h1>{{ t.onair_title }}</h1><span class="ch-rec">● REC</span></div>
  <p class="sec-lead">{{ t.onair_lead }}</p>
  <div class="onair-box">
    <div class="feed-frame">
      <div class="feed-top">
        <span class="cam">CAM-YOU</span>
        <span>ON AIR // GHOSTS</span>
        <span class="sig" id="camState">{{ t.onair_off }}</span>
        <span class="live"><i aria-hidden="true"></i>LIVE</span>
      </div>
      <div class="cam-shell">
        <div class="cam-frame">
          <video id="camVideo" playsinline autoplay muted aria-label="{{ t.onair_live }}"></video>
          <img id="camShot" alt="{{ t.onair_taken }}" hidden>
          <div class="cam-idle" id="camIdle">
            <svg viewBox="0 0 48 32" aria-hidden="true"><rect x="2" y="7" width="30" height="20" rx="3" fill="none" stroke="currentColor" stroke-width="2"/><path d="M32 14l12-6v18l-12-6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><circle cx="17" cy="17" r="5" fill="none" stroke="currentColor" stroke-width="2"/></svg>
            <p>{{ t.onair_off }}</p>
            <p class="onair-hint">{{ t.onair_tip }}</p>
          </div>
          <div class="cam-hud"><span id="camHud">STANDBY</span><b id="camTimer">00:00</b></div>
        </div>
        <div class="onair-side">
          <p class="onair-consent">{{ t.onair_consent }}</p>
          <p class="onair-hint">{{ t.onair_soon }}</p>
          <div class="cam-input">
            <label for="camName">{{ t.onair_name }}</label>
            <input id="camName" maxlength="40" autocomplete="off" spellcheck="false" placeholder="{{ t.onair_name_ph }}">
          </div>
          <div class="onair-actions">
            <button class="btn" id="camEnable" type="button">🎥 {{ t.onair_enable }}</button>
            <button class="btn" id="camShoot" type="button" hidden>📸 {{ t.onair_capture }}</button>
            <button class="btn" id="camSend" type="button" hidden>📡 {{ t.onair_send }}</button>
            <button class="btn ghost" id="camRetake" type="button" hidden>↺ {{ t.onair_retake }}</button>
          </div>
          <p class="onair-status" id="camStatus" role="status" aria-live="polite"></p>
          <a class="vault-back" href="{{ discord }}" target="_blank" rel="noopener noreferrer">{{ t.join }} ↗</a>
        </div>
      </div>
      <div class="feed-foot">
        <span>CAM-YOU</span>
        <span>NO AUDIO</span>
        <span class="warn">PRIVATE // CONSENT ONLY</span>
      </div>
    </div>
  </div>
</section>
<script>
(function () {
  var CSRF = {{ csrf_token|tojson }};
  var L = {
    nocam: {{ t.onair_nocam|tojson }},
    denied: {{ t.onair_denied|tojson }},
    live: {{ t.onair_live|tojson }},
    off: {{ t.onair_off|tojson }},
    taken: {{ t.onair_taken|tojson }},
    sending: {{ t.onair_sending|tojson }},
    ok: {{ t.onair_ok|tojson }},
    err: {{ t.onair_err|tojson }}
  };
  var video = document.getElementById('camVideo'),
      shot = document.getElementById('camShot'),
      idle = document.getElementById('camIdle'),
      btnOn = document.getElementById('camEnable'),
      btnShoot = document.getElementById('camShoot'),
      btnSend = document.getElementById('camSend'),
      btnRetake = document.getElementById('camRetake'),
      stateEl = document.getElementById('camState'),
      statusEl = document.getElementById('camStatus'),
      hud = document.getElementById('camHud'),
      timerEl = document.getElementById('camTimer'),
      nameEl = document.getElementById('camName');
  var stream = null, snap = null, startedAt = 0, tick = null;

  function say(text, cls) {
    statusEl.textContent = text || '';
    statusEl.className = 'onair-status' + (cls ? ' ' + cls : '');
    statusEl.removeAttribute('data-busy');
  }
  function busy(text) {
    statusEl.textContent = text;
    statusEl.className = 'onair-status';
    statusEl.setAttribute('data-busy', '1');
  }
  function p2(n) { return (n < 10 ? '0' : '') + n; }
  function startTimer() {
    startedAt = Date.now();
    if (tick) window.clearInterval(tick);
    tick = window.setInterval(function () {
      var s = Math.floor((Date.now() - startedAt) / 1000);
      timerEl.textContent = p2(Math.floor(s / 60)) + ':' + p2(s % 60);
    }, 500);
  }
  function stopStream() {
    if (stream) {
      stream.getTracks().forEach(function (t) { t.stop(); });
      stream = null;
    }
    video.srcObject = null;
    if (tick) { window.clearInterval(tick); tick = null; }
  }
  function start() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { say(L.nocam, 'err'); return; }
    busy(L.live + ' …');
    navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 960 } }, audio: false })
      .then(function (s) {
        stream = s;
        video.srcObject = s;
        var p = video.play();
        if (p && p.catch) p.catch(function () {});
        idle.hidden = true;
        shot.hidden = true;
        video.hidden = false;
        snap = null;
        btnOn.hidden = true;
        btnShoot.hidden = false;
        btnSend.hidden = true;
        btnRetake.hidden = true;
        stateEl.textContent = L.live;
        hud.textContent = 'REC';
        say(L.live, 'ok');
        startTimer();
      })
      .catch(function () { say(L.denied, 'err'); });
  }
  function capture() {
    if (!stream) { return; }
    var w = video.videoWidth || 1280, h = video.videoHeight || 960;
    var scale = Math.min(1, 900 / Math.max(w, h));
    var c = document.createElement('canvas');
    c.width = Math.round(w * scale);
    c.height = Math.round(h * scale);
    var ctx = c.getContext('2d');
    ctx.translate(c.width, 0);
    ctx.scale(-1, 1);
    ctx.drawImage(video, 0, 0, c.width, c.height);
    snap = c.toDataURL('image/jpeg', 0.84);
    shot.src = snap;
    shot.hidden = false;
    video.hidden = true;
    stopStream();
    btnShoot.hidden = true;
    btnSend.hidden = false;
    btnRetake.hidden = false;
    btnSend.disabled = false;
    stateEl.textContent = L.taken;
    hud.textContent = 'CAPTURED';
    say(L.taken, 'ok');
  }
  function send() {
    if (!snap) { return; }
    btnSend.disabled = true;
    busy(L.sending);
    fetch('/snap', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': CSRF },
      body: JSON.stringify({ image: snap, name: (nameEl.value || '').trim() })
    }).then(function (r) { return r.json().catch(function () { return { ok: false }; }); })
      .then(function (d) {
        if (d && d.ok) {
          say(L.ok, 'ok');
          btnSend.hidden = true;
          btnRetake.hidden = true;
          nameEl.disabled = true;
          stateEl.textContent = 'UPLINK OK';
          hud.textContent = 'SENT';
          snap = null;
        } else {
          say((d && d.error) || L.err, 'err');
          btnSend.disabled = false;
        }
      })
      .catch(function () { say(L.err, 'err'); btnSend.disabled = false; });
  }
  btnOn.addEventListener('click', start);
  btnShoot.addEventListener('click', capture);
  btnRetake.addEventListener('click', start);
  btnSend.addEventListener('click', send);
  window.addEventListener('pagehide', stopStream);
})();
</script>
{% endblock %}""",
}

app.jinja_loader = DictLoader(TEMPLATES)


def current_lang():
    lang = session.get("lang", "ar")
    return lang if lang in TEXT else "ar"


def csrf_token():
    tok = session.get("_csrf")
    if not tok:
        tok = secrets.token_urlsafe(32)
        session["_csrf"] = tok
    return tok


def csrf_ok():
    sent = request.form.get("csrf", "")
    if not sent:
        sent = request.headers.get("X-CSRF-Token", "")
    if not sent and request.is_json:
        data = request.get_json(silent=True) or {}
        sent = data.get("csrf", "") if isinstance(data, dict) else ""
    tok = session.get("_csrf", "")
    return bool(tok) and bool(sent) and hmac.compare_digest(str(sent), tok)


# ---- حماية بسيطة من الإسبام (فالذاكرة، كافية لموقع صغير) ----
_hits = {}
_hits_lock = threading.Lock()


def too_many(key, limit=4, window=600):
    now = time.time()
    with _hits_lock:
        if len(_hits) > 5000:
            for k in [k for k, v in _hits.items() if not v or now - v[-1] > window]:
                _hits.pop(k, None)
        recent = [t for t in _hits.get(key, []) if now - t < window]
        if len(recent) >= limit:
            _hits[key] = recent
            return True
        recent.append(now)
        _hits[key] = recent
    return False


def client_ip():
    return (request.remote_addr or "unknown").strip()


@app.after_request
def security_headers(resp):
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    resp.headers.setdefault("Permissions-Policy", "geolocation=(), camera=(self), microphone=(), payment=()")
    resp.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    resp.headers.setdefault("X-Permitted-Cross-Domain-Policies", "none")
    resp.headers.setdefault("X-XSS-Protection", "0")
    resp.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; "
        "img-src 'self' data:; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com data:; "
        "script-src 'self' 'unsafe-inline'; "
        "media-src 'self'; connect-src 'self'; "
        "frame-ancestors 'none'; base-uri 'self'; form-action 'self'; object-src 'none'"
    )
    if request.is_secure or SITE_URL.startswith("https://"):
        resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    if request.path in ("/contact", "/test-discord", "/vault", "/onair", "/snap"):
        resp.headers["Cache-Control"] = "no-store"
    if request.path in ("/test-discord", "/vault", "/snap"):
        resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    resp.headers["Server"] = "GHOSTS"
    return resp


@app.context_processor
def inject():
    lang = current_lang()
    owner_link = f"https://discord.com/users/{OWNER_DISCORD_ID.strip()}" if OWNER_DISCORD_ID.strip() else ""
    admin_link = f"https://discord.com/users/{ADMIN_DISCORD_ID.strip()}" if ADMIN_DISCORD_ID.strip() else ""
    ghost_link = f"https://discord.com/users/{GHOST_DISCORD_ID.strip()}" if GHOST_DISCORD_ID.strip() else ""
    return {"t": TEXT[lang], "lang": lang, "discord": DISCORD_INVITE, "owner_link": owner_link, "admin_link": admin_link, "ghost_link": ghost_link,
            "site_url": SITE_URL, "google_verification": GOOGLE_SITE_VERIFICATION, "csrf_token": csrf_token(),
            "discord_logo": DISCORD_LOGO, "avatar": AVATAR, "admin_avatar": ADMIN_AVATAR,
            "ghost_avatar": GHOST_AVATAR}


@app.route("/style.css")
def style():
    resp = Response(CSS, mimetype="text/css")
    resp.headers["Cache-Control"] = "public, max-age=600"
    return resp


@app.route("/bg.jpg")
def bg():
    resp = send_from_directory(os.path.dirname(os.path.abspath(__file__)), "bg.jpg")
    resp.headers["Cache-Control"] = "public, max-age=604800"
    return resp


MEDIA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media")
MEDIA_FILES = {"avatar.jpg", "admin_avatar.jpg", "ghost_avatar.jpg", "discord_logo.jpg"}


@app.route("/media/<name>")
def media(name):
    if name not in MEDIA_FILES:
        return Response("not found", status=404, mimetype="text/plain")
    resp = send_from_directory(MEDIA_DIR, name)
    resp.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    return resp


@app.route("/robots.txt")
def robots():
    body = "User-agent: *\nAllow: /\n" f"Sitemap: {SITE_URL}/sitemap.xml\n"
    return Response(body, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    today = datetime.now().strftime("%Y-%m-%d")
    pages = [("/", "1.0"), ("/services", "0.8"), ("/contact", "0.7"), ("/onair", "0.6")]
    items = "".join(
        f"<url><loc>{SITE_URL}{path}</loc><lastmod>{today}</lastmod>"
        f"<changefreq>weekly</changefreq><priority>{prio}</priority></url>"
        for path, prio in pages
    )
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
           f"{items}</urlset>")
    return Response(xml, mimetype="application/xml")


@app.route("/lang/<code>")
def set_lang(code):
    if code in TEXT:
        session["lang"] = code
    return redirect(request.referrer or url_for("home"))


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/services")
def services():
    return render_template("services.html")


def send_to_discord(text):
    """يرجع (نجح؟، شرح) بلا ما يظهر الرابط ولا أي سر."""
    url = DISCORD_WEBHOOK.strip().strip('"').strip("'")
    if not url:
        return False, "ما كانش رابط Webhook مضبوط فـ Environment Variables."
    if not (url.startswith("https://discord.com/api/webhooks/")
            or url.startswith("https://discordapp.com/api/webhooks/")):
        return False, "رابط الـ Webhook غير صالح. راجع الإعدادات."
    try:
        body = json.dumps({
            "content": text[:1900],
            # باش حتى واحد ما يتعمل منشن @everyone/@here عبر الفورم
            "allowed_mentions": {"parse": []},
        }).encode()
        req = urllib.request.Request(
            url, data=body,
            headers={"Content-Type": "application/json", "User-Agent": "MySiteBot/1.0"})
        r = urllib.request.urlopen(req, timeout=10)
        return True, f"نجح الإرسال (الكود {r.status})."
    except urllib.error.HTTPError as e:
        print(f"[webhook] HTTP {e.code}", flush=True)
        hints = {404: "الـ Webhook ممسوح أو الرابط غلط، اخلق واحد جديد.",
                 401: "الرابط ناقص أو فيه غلط، انسخو من جديد بزر Copy Webhook URL.",
                 403: "ديسكورد رفض الطلب.", 429: "بعثت بزاف، استنى شوية."}
        return False, hints.get(e.code, "ديسكورد رفض الطلب دابا.")
    except Exception:
        print("[webhook] connection failed", flush=True)
        return False, "ما قدرناش نوصلو لديسكورد دابا. جرّب من بعد."


def send_discord_photo(raw, name, ext):
    """كيصيفط صورة (JPEG/PNG) للويب هوك كـ attachment. ما كيتسجل حتى حاجة فالسيرفر."""
    url = DISCORD_WEBHOOK.strip().strip('"').strip("'")
    if not url:
        return False, "webhook_not_set"
    if not (url.startswith("https://discord.com/api/webhooks/")
            or url.startswith("https://discordapp.com/api/webhooks/")):
        return False, "bad_url"
    when = f"{datetime.now():%Y-%m-%d %H:%M}"
    ctype = "image/png" if ext == "png" else "image/jpeg"
    filename = f"ghosts-snap.{ext}"
    caption = "📸 **ON AIR // صورة جديدة من البث**"
    if name:
        caption += f"\n👤 `{name}`"
    payload = {
        "content": caption,
        "username": "GHOSTS // ON AIR",
        "allowed_mentions": {"parse": []},
        "attachments": [{"id": 0, "filename": filename,
                         "description": "Camera capture from the site (visitor consent)"}],
        "embeds": [{"color": 0xE03737, "footer": {"text": f"GHOSTS // {when}"},
                    "image": {"url": f"attachment://{filename}"}}],
    }
    boundary = "----GHOSTS" + secrets.token_hex(10)
    body = b"".join([
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"payload_json\"\r\n"
        f"Content-Type: application/json\r\n\r\n".encode(),
        json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"files[0]\"; "
        f"filename=\"{filename}\"\r\nContent-Type: {ctype}\r\n\r\n".encode(),
        raw,
        f"\r\n--{boundary}--\r\n".encode(),
    ])
    req = urllib.request.Request(
        url, data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                 "User-Agent": "MySiteBot/1.0"})
    try:
        r = urllib.request.urlopen(req, timeout=15)
        if 200 <= r.status < 300:
            return True, "ok"
        return False, f"http_{r.status}"
    except urllib.error.HTTPError as e:
        print(f"[snap] webhook HTTP {e.code}", flush=True)
        return False, f"http_{e.code}"
    except Exception:
        print("[snap] webhook connection failed", flush=True)
        return False, "conn"


def deliver(name, message):
    """وين تروح الرسالة: 1) الـ terminal  2) ملف messages.txt  3) ديسكورد (إذا حطيت Webhook)"""
    print(f"[رسالة جديدة] {name}: {message}", flush=True)
    try:
        with open("messages.txt", "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M} | {name} | {message}\n")
    except OSError:
        pass  # على جوجل الملفات للقراءة فقط، عادي
    ok, info = send_to_discord(f"📩 **{name}**\n{message}")
    print("[ديسكورد]", info, flush=True)


def notify_vault(name):
    """كيصيفط اسم اللي حل الباب للويب هوك باش الأدمن يعطيه رتبة الروم 13."""
    when = f"{datetime.now():%Y-%m-%d %H:%M}"
    msg = ("🚪 **الباب المخفي تحل**\n"
           f"👤 الاسم فديسكورد: **{name}**\n"
           f"🕒 {when}\n"
           "🎖️ عطيه رتبة الروم 13")
    print(f"[vault] opened by {name}", flush=True)
    try:
        with open("messages.txt", "a", encoding="utf-8") as f:
            f.write(f"{when} | VAULT | {name}\n")
    except OSError:
        pass
    ok, info = send_to_discord(msg)
    print("[ديسكورد]", info, flush=True)


@app.route("/test-discord")
def test_discord():
    """افتح /test-discord في المتصفح باش تعرف واش ديسكورد يخدم."""
    key = os.environ.get("TEST_DISCORD_KEY", "").strip()
    if key and not hmac.compare_digest(request.args.get("key", ""), key):
        return Response("404 Not Found", status=404, mimetype="text/plain; charset=utf-8")
    if too_many("test:" + client_ip(), limit=1, window=60):
        return Response("⏳ استنى شوية وعاود.", mimetype="text/plain; charset=utf-8")
    ok, info = send_to_discord("✅ تجربة من الموقع: إذا شفت هذه الرسالة، كلش يخدم.")
    mark = "✅" if ok else "❌"
    return Response(f"{mark} {info}", mimetype="text/plain; charset=utf-8")


@app.route("/vault", methods=["GET", "POST"])
def vault():
    """الباب المخفي: كلمة سرية واحدة، بلا ما تبان فالخريطة."""
    t = TEXT[current_lang()]
    if request.method == "POST":
        if not csrf_ok():
            flash(t["err"], "error")
            return redirect(url_for("vault"))
        if too_many("vault:" + client_ip(), limit=5, window=300):
            flash(t["vault_rate"], "error")
            return redirect(url_for("vault"))
        guess = "".join(request.form.get("code", "").split()).upper()
        name = " ".join(request.form.get("name", "").replace("\x00", "").split())[:80]
        if guess and hmac.compare_digest(guess.encode("utf-8"), VAULT_CODE.encode("utf-8")):
            session["vault"] = True
            session["vault_name"] = name or t["vault_no_name"]
            # إشعار الويب هوك: مرة كل 10 دقايق لكل IP باش ما يتعمروش الرسائل
            if not too_many("vaultnotify:" + client_ip(), limit=3, window=600):
                notify_vault(session["vault_name"])
            return redirect(url_for("vault"))
        flash(t["vault_wrong"], "error")
        session["vault_try_name"] = name
        return redirect(url_for("vault"))
    return render_template("vault.html", unlocked=bool(session.get("vault")),
                           vault_name=session.get("vault_name", ""),
                           try_name=session.pop("vault_try_name", ""))


@app.route("/contact", methods=["GET", "POST"])
def contact():
    t = TEXT[current_lang()]
    if request.method == "POST":
        # 1) فخ للبوتات: الخانة المخفية خاصها تبقى فارغة
        if request.form.get("website", ""):
            return redirect(url_for("contact"))
        # 2) رمز CSRF (ضد الفورمات المزورة)
        if not csrf_ok():
            flash(t["err"], "error")
            return redirect(url_for("contact"))
        # 3) حد للإرسال باش ما يتعمروش الرسائل
        if too_many("contact:" + client_ip(), limit=4, window=600):
            flash(t["rate"], "error")
            return redirect(url_for("contact"))

        name = " ".join(request.form.get("name", "").replace("\x00", "").split())[:80]
        message = request.form.get("message", "").replace("\x00", "").strip()[:1500]
        if not name or not message:
            flash(t["err"], "error")
        else:
            deliver(name, message)
            session.pop("_csrf", None)
            flash(t["ok"], "ok")
            return redirect(url_for("contact"))
    return render_template("contact.html")


@app.route("/healthz")
def healthz():
    """نقطة خفيفة للـ uptime monitor باش يبقى الموقع (والبوت) صاحي."""
    return Response("ok", mimetype="text/plain")


@app.route("/onair")
def onair():
    """كاميرا الزائر: تصوير بموافقة صريحة، وإرسال للويب هوك."""
    return render_template("onair.html")


@app.route("/snap", methods=["POST"])
def snap():
    """كياخد صورة dataURL من صفحة /onair وكيصيفطها للويب هوك (بلا تخزين)."""
    t = TEXT[current_lang()]

    def jout(obj, status=200):
        return Response(json.dumps(obj, ensure_ascii=False), status=status,
                        mimetype="application/json")

    if not csrf_ok():
        return jout({"ok": False, "error": t["onair_err"]}, 400)
    if request.content_length and request.content_length > 5_500_000:
        return jout({"ok": False, "error": t["onair_err"]}, 413)
    if too_many("snap:" + client_ip(), limit=3, window=600):
        return jout({"ok": False, "error": t["rate"]}, 429)
    if too_many("snapday:" + client_ip(), limit=20, window=86400):
        return jout({"ok": False, "error": t["rate"]}, 429)
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jout({"ok": False, "error": t["onair_err"]}, 400)
    img = data.get("image", "")
    name = " ".join(str(data.get("name", "")).replace("\x00", "").split())[:40]
    if not isinstance(img, str) or "," not in img:
        return jout({"ok": False, "error": t["onair_err"]}, 400)
    head, b64 = img.split(",", 1)
    if not head.startswith("data:image/") or ";base64" not in head:
        return jout({"ok": False, "error": t["onair_err"]}, 400)
    try:
        raw = base64.b64decode(b64, validate=True)
    except Exception:
        return jout({"ok": False, "error": t["onair_err"]}, 400)
    if not (600 <= len(raw) <= 3_500_000):
        return jout({"ok": False, "error": t["onair_err"]}, 400)
    if raw[:3] == b"\xff\xd8\xff":
        ext = "jpg"
    elif raw[:8] == b"\x89PNG\r\n\x1a\n":
        ext = "png"
    else:
        return jout({"ok": False, "error": t["onair_err"]}, 400)
    ok, info = send_discord_photo(raw, name, ext)
    if not ok:
        print(f"[snap] failed: {info}", flush=True)
        return jout({"ok": False, "error": t["onair_err"]}, 502)
    print(f"[snap] sent {len(raw) // 1024} KB", flush=True)
    return jout({"ok": True})


@app.errorhandler(413)
def too_big(_e):
    if request.path == "/snap":
        return Response(json.dumps({"ok": False, "error": TEXT[current_lang()]["onair_err"]}),
                        status=413, mimetype="application/json")
    return Response("413 Payload Too Large", status=413, mimetype="text/plain; charset=utf-8")


def _start_discord_bot():
    """كيبدا بوت ديسكورد فـ thread إلا كان التوكن مضبوط."""
    if os.environ.get("RUN_DISCORD_BOT", "1").strip() != "1":
        return
    token = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    if not token:
        print("[bot] DISCORD_BOT_TOKEN not set - bot disabled.", flush=True)
        return
    # مع Flask debug reloader، نبداو غير فالـ process اللي كيخدم فعلا
    if os.environ.get("FLASK_DEBUG") == "1" and os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        return
    try:
        from bot import run_bot
    except Exception as e:
        print(f"[bot] import failed: {type(e).__name__}: {e}", flush=True)
        return
    threading.Thread(target=run_bot, args=(token,), daemon=True, name="ghosts-bot").start()
    print("[bot] thread started", flush=True)


def _keepalive_loop():
    """Render ??????? ????? ??? 15 ????? ??? ?????. ??? ????? ????? /healthz
    ?? ???? ??????? ?? 10 ????? ??? ?????? ???? ???? ??? ????? cold start ????."""
    url = SITE_URL + "/healthz"
    time.sleep(120)
    while True:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "GHOSTS-keepalive/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                r.read(64)
        except Exception:
            pass
        time.sleep(600)


if os.environ.get("RENDER", "").lower() == "true":
    threading.Thread(target=_keepalive_loop, daemon=True, name="ghosts-keepalive").start()


_start_discord_bot()


if __name__ == "__main__":
    # PORT كيتحط أوتوماتيكيا فبزاف من المنصات (Render, Railway, Hugging Face...)
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)),
            debug=os.environ.get("FLASK_DEBUG") == "1")
