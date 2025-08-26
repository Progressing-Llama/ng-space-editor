import flet as ft
from ui.main_app import MainApp


def on_run_clicked(app):
    """Callback function when run button is clicked"""
    print("Run button clicked!")
    # Example: Update with a sample image
    # app.update_image("path/to/image.png")
    
    # For demonstration, we'll just set some text
    app.image_pane.image_control.content = ft.Text(
        "Run function triggered - ready to load image!",
        color=ft.Colors.GREEN
    )
    app.image_pane.update()


def main(page: ft.Page):
    page.title = "Flet Text Editor"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_min_width = 800
    page.window_min_height = 600
    
    app = MainApp(on_run_callback=on_run_clicked)
    page.add(app)


if __name__ == "__main__":
    ft.app(target=main)
