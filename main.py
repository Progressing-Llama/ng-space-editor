import flet as ft
from ui.main_app import MainApp


def main(page: ft.Page):
    page.title = "Flet Text Editor"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_min_width = 800
    page.window_min_height = 600
    
    app = MainApp()
    page.add(app)


if __name__ == "__main__":
    ft.app(target=main)
