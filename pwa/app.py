import json

from js import document
from pyodide.http import pyfetch

API = "http://localhost:8000/api/v1"


async def fetch_json(url, method="GET", body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    resp = await pyfetch(
        url,
        method=method,
        headers=headers,
        body=json.dumps(body) if body is not None else None,
    )
    return await resp.json()


def set_text(el_id, text):
    document.getElementById(el_id).innerText = text


token: str | None = None
current_role: str | None = None


def update_title():
    lang = document.getElementById("lang").value
    title_map = {"uz": "Kasbiy tanlov", "ru": "Профвыбор", "en": "Career choice"}
    set_text("title", title_map.get(lang, "Kasbiy tanlov"))


async def load_assessments():
    global token, current_role
    data = await fetch_json(f"{API}/assessments", token=token)
    if isinstance(data, dict) and data.get("detail"):
        document.getElementById("app").innerHTML = f"<p class='status status-error'>{data['detail']}</p>"
        return

    items = []
    for a in data:
        items.append(
            "<li class='list-item'>"
            f"<div><strong>{a['code']}</strong><br/><span class='card-subtitle'>v{a['version']} · {a['language'].upper()}</span></div>"
            "<span class='pill'>Diagnostika</span>"
            "</li>"
        )

    role_title = {
        "Oquvchi": "Mening testlarim",
        "MaktabPsixolog": "O'quvchilarim uchun testlar",
        "IlmiyRahbar": "Tadqiqot testlari",
        "SinfRaxbar": "Sinf uchun testlar",
        "OtaOna": "Farzandingiz natijalari uchun testlar",
        "Admin": "Tizim testlari",
    }.get(current_role, "Testlar")

    body_html = ""
    if not items:
        body_html = "<p class='status'>Hozircha testlar mavjud emas.</p>"
    else:
        body_html = (
            "<ul class='list'>" + "".join(items) + "</ul>"
        )

    extra_html = ""
    if current_role == "Oquvchi":
        extra_html = (
            "<div style='margin-top:0.9rem;'>"
            "<div class='card-subtitle'>Shaxsiy rivojlanish</div>"
            "<ul class='list'>"
            "<li class='list-item'><div><strong>\"Men tanlagan kasb\" dasturi</strong><br/><span class='card-subtitle'>8 bosqichli trening: orzular kartasi, professiogramma, qaror himoyasi</span></div></li>"
            "<li class='list-item'><div><strong>Tavsiyalar</strong><br/><span class='card-subtitle'>Psixometrik natijalaringiz asosida kasb yo'nalishlari</span></div></li>"
            "</ul>"
            "</div>"
        )
    elif current_role == "MaktabPsixolog":
        extra_html = (
            "<div style='margin-top:0.9rem;'>"
            "<div class='card-subtitle'>Psixolog paneli</div>"
            "<ul class='list'>"
            "<li class='list-item'><div><strong>Guruh monitoringi</strong><br/><span class='card-subtitle'>Sinflar bo'yicha test holati va tavsiyalar soni (keyingi bosqichda grafiklar bilan)</span></div></li>"
            "<li class='list-item'><div><strong>Treninglar</strong><br/><span class='card-subtitle'>\"Men tanlagan kasb\" bosqichlari bo'yicha o'quvchilar progressi</span></div></li>"
            "</ul>"
            "</div>"
        )
    elif current_role == "IlmiyRahbar":
        extra_html = (
            "<div style='margin-top:0.9rem;'>"
            "<div class='card-subtitle'>Tadqiqot va analitika</div>"
            "<ul class='list'>"
            "<li class='list-item'><div><strong>Pre/Post tahlil</strong><br/><span class='card-subtitle'>Treningdan oldin va keyin shkalalar o'zgarishini t-testi bilan tekshirish</span></div></li>"
            "<li class='list-item'><div><strong>SPSS/Excel eksport</strong><br/><span class='card-subtitle'>Anonim datasetni ilmiy maqolalar uchun yuklab olish</span></div></li>"
            "</ul>"
            "</div>"
        )
    elif current_role == "Admin":
        extra_html = (
            "<div style='margin-top:0.9rem;'>"
            "<div class='card-subtitle'>Administrator paneli</div>"
            "<ul class='list'>"
            "<li class='list-item'><div><strong>Rollar va huquqlar</strong><br/><span class='card-subtitle'>Foydalanuvchilarni boshqarish va RBAC sozlamalari</span></div></li>"
            "<li class='list-item'><div><strong>Audit log</strong><br/><span class='card-subtitle'>Tizimdagi asosiy harakatlarni kuzatish</span></div></li>"
            "</ul>"
            "</div>"
        )

    html = (
        f"<div class='card-subtitle'>{role_title}</div>"
        + body_html
        + extra_html
    )
    document.getElementById("app").innerHTML = html


async def login(event=None):
    global token, current_role
    username_el = document.getElementById("login_username")
    password_el = document.getElementById("login_password")
    status_el = document.getElementById("login_status")

    # OAuth2PasswordRequestForm uchun form-encoded yuboramiz
    body = f"username={username_el.value}&password={password_el.value}"
    try:
        resp = await pyfetch(
            f"{API}/auth/login",
            method="POST",
            body=body,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        if resp.status == 200:
            data = await resp.json()
            token = data["access_token"]
            status_el.className = "status status-success"
            # /auth/me orqali rol va kontaktlarni olamiz
            me = await fetch_json(f"{API}/auth/me", token=token)
            current_role = me.get("role")

            role_label = {
                "Oquvchi": "O'quvchi",
                "MaktabPsixolog": "Maktab psixologi",
                "IlmiyRahbar": "Ilmiy rahbar",
                "SinfRaxbar": "Sinf rahbari",
                "OtaOna": "Ota-ona",
                "Admin": "Administrator",
            }.get(current_role, current_role)

            status_el.innerText = f"Muvaffaqiyatli kirdingiz! Rolingiz: {role_label}"

            # Yuqoridagi sarlavhada rol badjini yangilash
            role_badge_el = document.getElementById("role_badge")
            role_badge_el.innerText = role_label
            role_badge_el.style.display = "inline-flex"

            await load_assessments()
        else:
            status_el.className = "status status-error"
            status_el.innerText = "Login xato"
    except Exception as e:
        status_el.className = "status status-error"
        status_el.innerText = f"Xatolik: {e}"


async def send_ai_message(event=None):
    global token
    msg_el = document.getElementById("ai_message")
    reply_el = document.getElementById("ai_reply")
    lang = document.getElementById("lang").value

    body = {"message": msg_el.value, "lang": lang}
    data = await fetch_json(f"{API}/ai/chat", method="POST", body=body, token=token)
    reply_el.innerText = data.get("reply", "") + "\n" + data.get("advice", "")


# Boshlang'ich sozlash
update_title()
document.getElementById("lang").addEventListener("change", lambda e: update_title())
document.getElementById("btn_login").addEventListener("click", login)
document.getElementById("btn_ai_send").addEventListener("click", send_ai_message)

