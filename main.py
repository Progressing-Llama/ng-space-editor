import subprocess

import flet as ft
from ui.main_app import MainApp


def on_run_clicked(app):
    """Callback function when run button is clicked"""
    print("Run button clicked!")
    
    # Get the current editor text
    editor_text = app.get_editor_text()
    
    # Save to a .cir file
    with open("circuit.cir", "w") as f:
        f.write(editor_text)
    
    # Run ngspice with the circuit file
    subprocess.run(["ngspice_con", "-b", "-o", "sim.log", "circuit.cir"])

    app.update_image("my_plot.svg")
    app.image_pane.update()


def main(page: ft.Page):
    page.title = "Flet Text Editor"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_min_width = 800
    page.window_min_height = 600
    
    # Create file pickers at page level
    open_file_picker = ft.FilePicker()
    save_file_picker = ft.FilePicker()
    page.overlay.extend([open_file_picker, save_file_picker])
    
    app = MainApp(
        on_run_callback=on_run_clicked,
        open_file_picker=open_file_picker,
        save_file_picker=save_file_picker
    )
    page.add(app)


if __name__ == "__main__":
    ft.app(target=main)
