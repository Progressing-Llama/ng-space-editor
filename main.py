import subprocess

import flet as ft
from ui.main_app import MainApp


def on_run_clicked(app):
    """Callback function when run button is clicked"""
    print("Run button clicked!")
    # Example: Update with a sample image
    subprocess.run(["ngspice_con", "-b", "-o", "sim.log", "prac_2.cir"])

    app.update_image("my_plot.svg")
    
    # For demonstration, we'll just set some text
    #app.image_pane.image_control.content = ft.Image("")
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
