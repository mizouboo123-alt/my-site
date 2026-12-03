"""
موقعي - ملف واحد كامل (عربي / English)
التشغيل:  pip install flask   ثم   python app.py
"""
from flask import (Flask, send_from_directory, render_template, request, redirect, url_for,
                   flash, Response, session)
from jinja2 import DictLoader
import os, json, urllib.request, urllib.error
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "غيّر-هذا-المفتاح")

# ---------------- إعدادات تقدر تبدلها ----------------
DISCORD_INVITE = "https://discord.gg/KXG6T8kUY"
# رقم حسابك في ديسكورد (User ID) باش كي يكليكي واحد على بطاقة المدير يدخل لحسابك.
# مثال: OWNER_DISCORD_ID = "123456789012345678"
OWNER_DISCORD_ID = "1562196582026182675"
# رابط Webhook تاع ديسكورد (سرّي) — ما كيتكتبش فالكود، كيتقرا من Environment Variable
# فـ Render: Dashboard ← Environment ← Add Environment Variable ← DISCORD_WEBHOOK
# محلياً: فـ PowerShell دير  $env:DISCORD_WEBHOOK="https://discord.com/api/webhooks/..."
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK", "").strip()

# رابط الموقع العمومي (كيستعمل فـ sitemap و Open Graph و canonical)
SITE_URL = os.environ.get("SITE_URL", "https://my-site-iz0h.onrender.com").rstrip("/")
# كود التحقق ديال Google Search Console (HTML tag) — كيتحط من Environment Variables
GOOGLE_SITE_VERIFICATION = os.environ.get("GOOGLE_SITE_VERIFICATION", "").strip()

# ---------------- النصوص بالعربية والإنجليزية ----------------
TEXT = {
    "ar": {
        "dir": "rtl", "name": "GHOSTS", "lang_btn": "English", "other": "en",
        "home": "الرئيسية", "services_nav": "الخدمات", "contact_nav": "اتصل بنا",
        "tagline": "إذا عندك أي مشكل أو استفسار أو فكرة، ما عليك غير تكتبها.",
        "hero_p": "مرحبا بك في موقع المساعدة أو التعليم.",
        "desc": "موقع GHOSTS: مساعدة تقنية، دروس مبسطة بالعربية، واستفسارات. انضم لسيرفر ديسكورد 𝐆𝐇𝐎𝐒𝐓𝐒.",
        "keywords": "مساعدة تقنية, تعلم, دروس عربية, ديسكورد, سيرفر GHOSTS, استفسار",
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
        "tagline": "Got a problem, a question or an idea? Just write it to us.",
        "hero_p": "Welcome to our help or education website.",
        "desc": "GHOSTS: tech help, simple lessons and answers to your questions. Join our Discord server.",
        "keywords": "tech help, learning, tutorials, discord, GHOSTS server, questions",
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
CSS = r""":root{color-scheme:dark;--bg:#0e1a1c;--ink:#e8f0ee;--teal:#5fc2c9;--sun:#f2a541;--line:rgba(255,255,255,.18)}
*{box-sizing:border-box}
body{margin:0;background:linear-gradient(rgba(8,14,16,.68),rgba(8,14,16,.82)),url('/bg.gif') center/cover fixed no-repeat,var(--bg);min-height:100vh;color:var(--ink);font-family:Tajawal,system-ui,sans-serif;line-height:1.8;font-size:18px}
.bar{display:flex;justify-content:space-between;align-items:center;padding:1rem 6vw;border-bottom:1px solid var(--line);flex-wrap:wrap;gap:.5rem}
.logo{font-weight:800;font-size:1.4rem;color:var(--teal);text-decoration:none}
nav a{margin-inline-start:1.4rem;color:var(--ink);text-decoration:none}
nav a:hover,nav a:focus-visible{color:var(--teal);text-decoration:underline}
.hero{padding:12vh 6vw 8vh;max-width:60rem}
.hero h1{font-size:clamp(2.2rem,6vw,4.2rem);line-height:1.25;font-weight:800;margin:0 0 1rem}
.hero p{max-width:36rem;margin:0 0 2rem}
.btn{display:inline-block;background:var(--sun);color:#10282b;border:0;padding:.7rem 1.8rem;font:inherit;font-weight:800;border-radius:6px;text-decoration:none;cursor:pointer}
.btn:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(16rem,1fr));gap:2rem;padding:2rem 6vw 6vh}
.grid article{border-top:4px solid var(--teal);padding-top:1rem}
h2{margin:0 0 .3rem;font-size:1.3rem}
.page{padding:6vh 6vw;max-width:44rem}
.row{padding:1rem 0;border-bottom:1px solid var(--line)}
form{display:grid;gap:1rem}
label{display:grid;gap:.3rem;font-weight:500}
input,textarea{font:inherit;padding:.6rem;border:1px solid var(--line);border-radius:6px;background:transparent;color:inherit}
.flash{padding:.6rem 1rem;border-radius:6px}
.flash.ok{background:#1b7f5c;color:#fff}.flash.error{background:#b3261e;color:#fff}
.langbtn{border:1px solid var(--line);padding:.15rem .8rem;border-radius:6px;font-weight:500}
.top{display:grid;grid-template-columns:1.1fr 15rem .9fr;gap:2.5rem;align-items:center;padding:0 6vw}
.top .hero{padding:10vh 0 6vh;max-width:none}
.top .hero h1{font-size:clamp(2rem,4vw,3.3rem)}
.top .about{margin:6vh 0}
.top .owner{align-self:start;margin-top:3vh}
@media (max-width:1100px){.top{grid-template-columns:1fr;gap:0}.top .about{margin:0 0 4vh}.top .owner{margin:2rem auto 4vh;width:min(100%,16rem)}}
a.owner{display:block;color:inherit;text-decoration:none;transition:transform .15s,box-shadow .15s}
a.owner:hover,a.owner:focus-visible{transform:translateY(-3px);box-shadow:0 0 40px rgba(255,50,50,.45),inset 0 0 22px rgba(0,0,0,.6);outline:none}
a.owner:focus-visible{outline:3px solid var(--sun);outline-offset:3px}
.about{margin:0 6vw 8vh;max-width:44rem;padding:1.5rem 2rem;background:rgba(0,0,0,.45);border-inline-start:4px solid #d62828}
.about h2{font-size:1.6rem;margin:0 0 .5rem}
.about>p{margin:0 0 1.2rem}
.ideas{list-style:none;margin:0 0 1.6rem;padding:0;display:grid;gap:.9rem}
.ideas li{display:grid;gap:.1rem}
.ideas strong{color:var(--sun)}
.ideas span{opacity:.9}
.owner{position:relative;text-align:center;padding:2.2rem 1.2rem 1.4rem;background:linear-gradient(160deg,rgba(60,12,18,.78),rgba(8,8,10,.88));border:1px solid rgba(214,40,40,.55);border-radius:14px;box-shadow:0 0 28px rgba(214,40,40,.25),inset 0 0 22px rgba(0,0,0,.6)}
.owner::before,.owner::after{content:"";position:absolute;width:22px;height:22px;border:2px solid #d62828;pointer-events:none}
.owner::before{top:8px;inset-inline-start:8px;border-width:2px 0 0 2px}
.owner::after{bottom:8px;inset-inline-end:8px;border-width:0 2px 2px 0}
[dir=rtl] .owner::before{border-width:2px 2px 0 0}
[dir=rtl] .owner::after{border-width:0 0 2px 2px}
.crown{position:absolute;top:-1.1rem;inset-inline:0;font-size:1.9rem;filter:drop-shadow(0 0 8px rgba(242,165,65,.8))}
.avatar{width:6.5rem;height:6.5rem;margin:0 auto .8rem;border-radius:50%;overflow:hidden;background:#582a30;border:2px solid #d62828;box-shadow:0 0 18px 3px rgba(214,40,40,.6);animation:glow 3.5s ease-in-out infinite}
.avatar img{width:100%;height:100%;display:block;object-fit:cover}
@keyframes glow{50%{box-shadow:0 0 28px 8px rgba(255,50,50,.85)}}
@media (prefers-reduced-motion:reduce){.avatar{animation:none}}
.oname{margin:0;font:italic 800 1.8rem Georgia,"Times New Roman",serif;color:#7b8cff;text-shadow:0 0 12px rgba(80,100,255,.8);letter-spacing:.05em}
.orn{display:flex;align-items:center;gap:.5rem;margin:.5rem 0}
.orn i{flex:1;height:1px;background:linear-gradient(90deg,transparent,#d62828)}
.orn i:last-child{background:linear-gradient(90deg,#d62828,transparent)}
.orn b{color:#d62828;font-size:.7rem}
.orole{margin:0;display:inline-block;padding:.1rem 1.2rem;border:1px solid var(--sun);border-radius:99px;color:var(--sun);font-weight:800;letter-spacing:.05em}
.dwrap{display:flex;align-items:center;gap:.7rem}
.dtext{color:var(--ink);text-decoration:none;font-weight:500}
.dtext:hover,.dtext:focus-visible{color:var(--sun);text-decoration:underline}
.discord{display:inline-flex;align-items:center;justify-content:center;width:3rem;height:3rem;border-radius:50%;overflow:hidden;background:#000;box-shadow:0 0 12px 2px rgba(220,30,30,.65),0 0 0 1px rgba(220,30,30,.8);transition:transform .15s,box-shadow .15s}
.discord img{width:100%;height:100%;display:block;object-fit:cover}
.discord:hover,.discord:focus-visible{transform:scale(1.1);box-shadow:0 0 22px 6px rgba(255,40,40,.9),0 0 0 1px #ff3b3b;outline:none}
.discord:focus-visible{outline:3px solid var(--sun);outline-offset:3px}
footer{padding:2rem 6vw;border-top:1px solid var(--line);opacity:.7}
"""

# ---------------- القوالب (HTML) ----------------
TEMPLATES = {
    "base.html": r"""<!DOCTYPE html>
<html lang="{{ lang }}" dir="{{ t.dir }}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}{{ t.name }}{% endblock %}</title>
  <meta name="description" content="{{ t.desc }}">
  <meta name="keywords" content="{{ t.keywords }}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{{ site_url }}{{ request.path }}">
  {% if google_verification %}<meta name="google-site-verification" content="{{ google_verification }}">{% endif %}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{{ t.name }}">
  <meta property="og:title" content="{{ self.title() }}">
  <meta property="og:description" content="{{ t.desc }}">
  <meta property="og:url" content="{{ site_url }}{{ request.path }}">
  <meta property="og:locale" content="{{ 'ar_MA' if lang == 'ar' else 'en_US' }}">
  <meta name="twitter:card" content="summary">
  <meta name="theme-color" content="#0e1a1c">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{{ url_for('style') }}">
</head>
<body>
  <header class="bar">
    <a class="logo" href="{{ url_for('home') }}">{{ t.name }}</a>
    <nav>
      <a href="{{ url_for('home') }}">{{ t.home }}</a>
      <a href="{{ url_for('services') }}">{{ t.services_nav }}</a>
      <a href="{{ url_for('contact') }}">{{ t.contact_nav }}</a>
      <a class="langbtn" href="{{ url_for('set_lang', code=t.other) }}">{{ t.lang_btn }}</a>
    </nav>
    <div class="dwrap">
      <a class="discord" href="{{ discord }}" target="_blank" rel="noopener noreferrer" aria-label="{{ t.discord }}" title="{{ t.discord }}"><img src="data:image/jpeg;base64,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" alt="" width="48" height="48"></a>
      <a class="dtext" href="{{ discord }}" target="_blank" rel="noopener noreferrer">{{ t.welcome }}</a>
    </div>
  </header>
  <main>{% block content %}{% endblock %}</main>
  <footer>© {{ t.name }}</footer>
</body>
</html>""",
    "index.html": r"""{% extends "base.html" %}
{% block content %}
<div class="top">
<section class="hero">
  <h1>{{ t.tagline }}</h1>
  <p>{{ t.hero_p }}</p>
  <a class="btn" href="{{ url_for('contact') }}">{{ t.cta }}</a>
</section>
{% set tag = "a" if owner_link else "aside" %}
<{{ tag }} class="owner"{% if owner_link %} href="{{ owner_link }}" target="_blank" rel="noopener noreferrer" aria-label="R.AMI"{% endif %}>
  <div class="crown" aria-hidden="true">👑</div>
  <div class="avatar"><img src="data:image/png;base64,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" alt="R.AMI" width="104" height="104"></div>
  <h3 class="oname">R.AMI</h3>
  <div class="orn" aria-hidden="true"><i></i><b>◆</b><i></i></div>
  <p class="orole">{{ t.owner_role }}</p>
</{{ tag }}>
<section class="about">
  <h2>{{ t.about_title }}</h2>
  <p>{{ t.about_text }}</p>
  <ul class="ideas">
    {% for i in t.ideas %}
    <li><strong>{{ i.title }}</strong><span>{{ i.text }}</span></li>
    {% endfor %}
  </ul>
  <a class="btn" href="{{ discord }}" target="_blank" rel="noopener noreferrer">{{ t.join }}</a>
</section>
</div>
<section class="grid">
  {% for s in t.services %}
  <article><h2>{{ s.title }}</h2><p>{{ s.text }}</p></article>
  {% endfor %}
</section>
{% endblock %}""",
    "services.html": r"""{% extends "base.html" %}
{% block title %}{{ t.services_title }} · {{ t.name }}{% endblock %}
{% block content %}
<section class="page"><h1>{{ t.services_title }}</h1>
  {% for s in t.services %}
  <article class="row"><h2>{{ s.title }}</h2><p>{{ s.text }}</p></article>
  {% endfor %}
</section>
{% endblock %}""",
    "contact.html": r"""{% extends "base.html" %}
{% block title %}{{ t.contact_title }} · {{ t.name }}{% endblock %}
{% block content %}
<section class="page"><h1>{{ t.contact_title }}</h1>
  {% with msgs = get_flashed_messages(with_categories=true) %}
    {% for cat, m in msgs %}<p class="flash {{ cat }}">{{ m }}</p>{% endfor %}
  {% endwith %}
  <form method="post">
    <label>{{ t.f_name }} <input name="name" required></label>
    <label>{{ t.f_message }} <textarea name="message" rows="5" required></textarea></label>
    <button class="btn" type="submit">{{ t.send }}</button>
  </form>
</section>
{% endblock %}""",
}
app.jinja_loader = DictLoader(TEMPLATES)


def current_lang():
    lang = session.get("lang", "ar")
    return lang if lang in TEXT else "ar"


@app.context_processor
def inject():
    lang = current_lang()
    owner_link = f"https://discord.com/users/{OWNER_DISCORD_ID.strip()}" if OWNER_DISCORD_ID.strip() else ""
    return {"t": TEXT[lang], "lang": lang, "discord": DISCORD_INVITE, "owner_link": owner_link,
            "site_url": SITE_URL, "google_verification": GOOGLE_SITE_VERIFICATION}


@app.route("/style.css")
def style():
    return Response(CSS, mimetype="text/css")


@app.route("/bg.gif")
def bg():
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "bg.gif")


@app.route("/robots.txt")
def robots():
    body = "User-agent: *\nAllow: /\n" f"Sitemap: {SITE_URL}/sitemap.xml\n"
    return Response(body, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    today = datetime.now().strftime("%Y-%m-%d")
    pages = [("/", "1.0"), ("/services", "0.8"), ("/contact", "0.7")]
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
    """يرجع (نجح؟، شرح) بلا ما يظهر الرابط"""
    url = DISCORD_WEBHOOK.strip().strip('"').strip("'")
    if not url:
        return False, "ما كانش رابط Webhook في الملف (السطر فارغ)."
    if not url.startswith("https://discord"):
        return False, "الرابط ما يبدأش بـ https://discord.com/api/webhooks/ ... راجع النسخ."
    try:
        body = json.dumps({"content": text[:1900]}).encode()
        req = urllib.request.Request(
            url, data=body,
            headers={"Content-Type": "application/json", "User-Agent": "MySiteBot/1.0"})
        r = urllib.request.urlopen(req, timeout=10)
        return True, f"نجح الإرسال (الكود {r.status})."
    except urllib.error.HTTPError as e:
        hints = {404: "الـ Webhook ممسوح أو الرابط غلط، اخلق واحد جديد.",
                 401: "الرابط ناقص أو فيه غلط، انسخو من جديد بزر Copy Webhook URL.",
                 403: "ديسكورد رفض الطلب.", 429: "بعثت بزاف، استنى شوية."}
        return False, f"ديسكورد رد بخطأ {e.code}. " + hints.get(e.code, "")
    except Exception as e:
        return False, f"ما قدرش يوصل لديسكورد: {e}. تأكد من الإنترنت، وجرّب VPN أو بيانات الهاتف."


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


@app.route("/test-discord")
def test_discord():
    """افتح /test-discord في المتصفح باش تعرف واش ديسكورد يخدم"""
    ok, info = send_to_discord("✅ تجربة من الموقع: إذا شفت هذه الرسالة، كلش يخدم.")
    mark = "✅" if ok else "❌"
    return Response(f"{mark} {info}", mimetype="text/plain; charset=utf-8")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    t = TEXT[current_lang()]
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        message = request.form.get("message", "").strip()
        if not name or not message:
            flash(t["err"], "error")
        else:
            deliver(name, message)
            flash(t["ok"], "ok")
            return redirect(url_for("contact"))
    return render_template("contact.html")


if __name__ == "__main__":
    # PORT كيتحط أوتوماتيكيا فبزاف من المنصات (Render, Railway, Hugging Face...)
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)),
            debug=os.environ.get("FLASK_DEBUG") == "1")
