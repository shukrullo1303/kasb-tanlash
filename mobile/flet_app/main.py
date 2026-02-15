import flet as ft
# ft ichida colors yo'qligi uchun uni qo'lda bog'lab qo'yamiz
ft.colors = ft.Colors

import requests

API = "http://localhost:8000/api/v1"


def main(page: ft.Page):
    page.title = "Kasbiy tanlov (Mobile)"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 16
    page.vertical_alignment = ft.MainAxisAlignment.START

    token: str | None = None
    current_role: str | None = None

    # --- UI elementlar ---
    status = ft.Text("Kirish qiling", color=ft.colors.GREY)
    role_badge = ft.Chip(
        label=ft.Text("", size=11),
        bgcolor=ft.colors.with_opacity(0.15, ft.colors.GREEN_ACCENT),
        # side=ft.BorderSide(1, ft.colors.GREEN_ACCENT_400),
        visible=False,
    )

    username = ft.TextField(
        label="Telefon yoki email",
        border_radius=12,
        dense=True,
    )
    password = ft.TextField(
        label="Parol",
        password=True,
        can_reveal_password=True,
        border_radius=12,
        dense=True,
    )

    assessments_list = ft.Column(spacing=6, scroll=ft.ScrollMode.AUTO)
    extra_panel = ft.Column(spacing=6, scroll=ft.ScrollMode.AUTO)

    # --- Backend bilan integratsiya yordamchi ---
    def auth_headers():
        nonlocal token
        return {"Authorization": f"Bearer {token}"} if token else {}

    def load_assessments():
        nonlocal token, current_role
        if not token:
            return
        r = requests.get(f"{API}/assessments", headers=auth_headers())
        if r.status_code != 200:
            assessments_list.controls = [
                ft.Text("Testlarni yuklashda xatolik.", color=ft.colors.RED_300)
            ]
            page.update()
            return

        data = r.json()
        cards: list[ft.Control] = []
        for a in data:
            cards.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(a["code"], weight=ft.FontWeight.BOLD),
                                    ft.Text(
                                        f"v{a['version']} · {a['language'].upper()}",
                                        size=11,
                                        color=ft.colors.GREY,
                                    ),
                                ],
                                spacing=2,
                                tight=True,
                            ),
                            ft.Chip(
                                label=ft.Text("Diagnostika", size=10),
                                bgcolor=ft.colors.with_opacity(
                                    0.15, ft.colors.BLUE_ACCENT
                                ),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=10,
                    border_radius=12,
                    border=ft.border.all(1, ft.colors.with_opacity(0.3, "white")),
                )
            )

        if not cards:
            cards = [ft.Text("Hozircha testlar mavjud emas.", color=ft.colors.GREY)]

        assessments_list.controls = cards

        # Rolga mos qo‘shimcha panel
        role_title = {
            "Oquvchi": "\"Men tanlagan kasb\" va tavsiyalar",
            "MaktabPsixolog": "Psixolog paneli",
            "IlmiyRahbar": "Tadqiqot va analitika",
            "SinfRaxbar": "Sinf monitoringi",
            "OtaOna": "Farzandingiz natijalari",
            "Admin": "Administrator paneli",
        }.get(current_role, "Panel")

        extra_cards: list[ft.Control] = [ft.Text(role_title, weight=ft.FontWeight.BOLD)]

        if current_role == "Oquvchi":
            extra_cards.append(
                ft.ListTile(
                    title=ft.Text("\"Men tanlagan kasb\" dasturi"),
                    subtitle=ft.Text(
                        "8 bosqich: orzular kartasi, professiogramma, qaror himoyasi va boshqalar.",
                        size=11,
                    ),
                    leading=ft.Icon(ft.icons.FLAG_CIRCLE),
                )
            )
            extra_cards.append(
                ft.ListTile(
                    title=ft.Text("Kasbiy tavsiyalar"),
                    subtitle=ft.Text(
                        "Psixometrik natijalaringiz asosida TOP yo'nalishlar.",
                        size=11,
                    ),
                    leading=ft.Icon(ft.icons.STAR_ROUNDED),
                )
            )
        elif current_role == "MaktabPsixolog":
            extra_cards.append(
                ft.ListTile(
                    title=ft.Text("Guruh monitoringi"),
                    subtitle=ft.Text(
                        "Sinflar bo'yicha test holati va tavsiyalar soni (grafiklar keyingi bosqichda).",
                        size=11,
                    ),
                    leading=ft.Icon(ft.icons.GROUP),
                )
            )
            extra_cards.append(
                ft.ListTile(
                    title=ft.Text("Treninglar progressi"),
                    subtitle=ft.Text(
                        "\"Men tanlagan kasb\" bosqichlari bo'yicha o'quvchilar yurishi.",
                        size=11,
                    ),
                    leading=ft.Icon(ft.icons.SHOW_CHART),
                )
            )
        elif current_role == "IlmiyRahbar":
            extra_cards.append(
                ft.ListTile(
                    title=ft.Text("Pre/Post tahlil"),
                    subtitle=ft.Text(
                        "Treningdan oldin va keyin shkalalar o'zgarishini t-test bilan ko‘rish.",
                        size=11,
                    ),
                    leading=ft.Icon(ft.icons.ANALYTICS),
                )
            )
            extra_cards.append(
                ft.ListTile(
                    title=ft.Text("SPSS/Excel eksport"),
                    subtitle=ft.Text(
                        "Anonim datasetni ilmiy ishlarda foydalanish uchun yuklab olish.",
                        size=11,
                    ),
                    leading=ft.Icon(ft.icons.TABLE_VIEW),
                )
            )
        elif current_role == "Admin":
            extra_cards.append(
                ft.ListTile(
                    title=ft.Text("Rollar va huquqlar"),
                    subtitle=ft.Text(
                        "Foydalanuvchilarni boshqarish va RBAC sozlamalari.",
                        size=11,
                    ),
                    leading=ft.Icon(ft.icons.ADMIN_PANEL_SETTINGS),
                )
            )
            extra_cards.append(
                ft.ListTile(
                    title=ft.Text("Audit log"),
                    subtitle=ft.Text(
                        "Tizimdagi asosiy harakatlarni kuzatish.",
                        size=11,
                    ),
                    leading=ft.Icon(ft.icons.LIST_ALT),
                )
            )

        extra_panel.controls = extra_cards
        page.update()

    def login(e):
        nonlocal token, current_role
        resp = requests.post(
            f"{API}/auth/login",
            data={"username": username.value, "password": password.value},
        )
        if resp.status_code == 200:
            token = resp.json()["access_token"]
            # /auth/me orqali rolni olamiz
            me_resp = requests.get(f"{API}/auth/me", headers=auth_headers())
            if me_resp.status_code == 200:
                me = me_resp.json()
                current_role = me.get("role")
            role_label = {
                "Oquvchi": "O'quvchi",
                "MaktabPsixolog": "Maktab psixologi",
                "IlmiyRahbar": "Ilmiy rahbar",
                "SinfRaxbar": "Sinf rahbari",
                "OtaOna": "Ota-ona",
                "Admin": "Administrator",
            }.get(current_role, current_role)

            status.value = f"Muvaffaqiyatli kirdingiz! Rolingiz: {role_label}"
            status.color = ft.colors.GREEN_ACCENT_200

            role_badge.label.value = role_label or ""
            role_badge.visible = True

            load_assessments()
        else:
            status.value = "Login xato"
            status.color = ft.colors.RED_300
        page.update()

    # --- Layout ---
    page.add(
        ft.Column(
            [
                ft.Row(
                    [
                        ft.Text("Kasbiy tanlov", size=20, weight=ft.FontWeight.BOLD),
                        role_badge,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Divider(),
                ft.Text("Kirish", size=14, weight=ft.FontWeight.W_600),
                username,
                password,
                ft.ElevatedButton("Kirish", on_click=login),
                status,
                ft.Divider(),
                ft.Text("Testlar", size=14, weight=ft.FontWeight.W_600),
                assessments_list,
                ft.Divider(),
                extra_panel,
            ],
            spacing=8,
            expand=True,
        )
    )


if __name__ == "__main__":
    ft.app(target=main)

