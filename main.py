import subprocess

import flet as ft
from ui.main_app import MainApp


def on_run_clicked(app):
    """Callback function when run button is clicked"""
    import os
    import datetime
    
    # Get the current editor text
    editor_text = app.get_editor_text()
    
    # Use the directory from the last file operation or current dir
    save_dir = os.path.join(os.getcwd(), "tmp")
    
    # Delete existing log and output image
    log_file = os.path.join(save_dir, "sim.log")
    image_file = os.path.join(save_dir, "my_plot.svg")
    sim_csv_file = os.path.join(save_dir, "simulation_results.csv")
    
    if os.path.exists(log_file):
        os.remove(log_file)
    if os.path.exists(image_file):
        os.remove(image_file)
    if os.path.exists(sim_csv_file):
        os.remove(sim_csv_file)
    
    # Get current tab filename or use default
    import os
    current_tab_name = "tmp.cir"
    
    circuit_file = os.path.join(save_dir, current_tab_name)
    with open(circuit_file, "w") as f:
        f.write(editor_text)
    
    # Record start time
    start_time = datetime.datetime.now()
    start_time_str = start_time.strftime("%Y-%m-%d %H:%M:%S")
    
    # Run ngspice with the circuit file
    print(save_dir)
    subprocess.run(
        ["ngspice_con", "-b", "-o", log_file, circuit_file]
    )

    if app.editor_area.tabs.tabs:
        current_tab = app.editor_area.tabs.tabs[app.editor_area.tabs.selected_index]
        current_tab_name = current_tab.text

    run_info = {
        "filename": os.path.join(app.current_working_dir, current_tab_name)
    }
    
    # Calculate runtime
    end_time = datetime.datetime.now()
    runtime = end_time - start_time
    
    # Read the simulation log
    console_text = ""
    log_found = True
    try:
        with open(log_file, 'r') as f:
            console_text = f.read()
    except FileNotFoundError:
        console_text = "Simulation log file not found"
        log_found = False
        app.show_message("Error: sim.log file not found")
    
    # Update console with header and output
    header_text = f"Run started: {start_time_str} | Runtime: {runtime.total_seconds():.2f}s"
    app.update_console(header_text, console_text)
    
    # Store run info in image pane for info dialog
    app.image_pane.last_run_info = run_info
    
    # Look for the image in the working directory
    image_found = True
    try:
        if os.path.exists(image_file):
            app.update_image(image_file)
        else:
            image_found = False
            if log_found:  # Only show image error if log was found
                app.show_message("Error: Output image (my_plot.svg) not found")
    except Exception as e:
        app.show_message(f"Error loading image: {str(e)}")
    
    app.image_pane.update()


def main(page: ft.Page):
    page.title = "Flet Text Editor"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.PINK)

    page.window_min_width = 800
    page.window_min_height = 600

    page.padding = ft.padding.all(0)
    
    # Create file pickers at page level
    open_file_picker = ft.FilePicker()
    save_file_picker = ft.FilePicker()
    page.overlay.extend([open_file_picker, save_file_picker])
    page.open_file_picker = open_file_picker
    page.save_file_picker = save_file_picker
    
    app = MainApp(
        on_run_callback=on_run_clicked,
        open_file_picker=open_file_picker,
        save_file_picker=save_file_picker
    )
    page.add(app)


if __name__ == "__main__":
    ft.app(target=main)
