import subprocess

import flet as ft
from ui.main_app import MainApp


def on_run_clicked(app):
    """Callback function when run button is clicked"""
    print("Run button clicked!")
    
    # Get the current editor text
    editor_text = app.get_editor_text()
    
    # Use the directory from the last file operation or current dir
    import os
    save_dir = app.current_working_dir if app.current_working_dir else os.getcwd()
    
    # Save to a .cir file in the working directory
    circuit_file = os.path.join(save_dir, "circuit.cir")
    with open(circuit_file, "w") as f:
        f.write(editor_text)
    
    # Run ngspice with the circuit file in the working directory
    subprocess.run(
        ["ngspice_con", "-b", "-o", "sim.log", "circuit.cir"],
        cwd=save_dir
    )

    # Look for the image in the working directory
    image_path = os.path.join(save_dir, "my_plot.svg")
    app.update_image(image_path)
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
