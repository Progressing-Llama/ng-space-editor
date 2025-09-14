import flet as ft
from ui.taskbar import TaskBar
from ui.editor_area import EditorArea
from ui.image_pane import ImagePane

import os

import re

def get_text_between(text, start_key, end_key):
    pattern = re.escape(start_key) + r"(.*?)" + re.escape(end_key)
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return None

def replace_text_between(text, start_key, end_key, replacement):
    pattern = re.escape(start_key) + r"(.*?)" + re.escape(end_key)
    return re.sub(pattern, start_key + replacement + end_key, text, flags=re.DOTALL)

class MainApp(ft.Container):
    def __init__(self, on_run_callback=None, open_file_picker=None, save_file_picker=None):
        super().__init__()
        self.expand = True
        self.on_run_callback = on_run_callback
        self.open_file_picker = open_file_picker
        self.save_file_picker = save_file_picker
        self.current_working_dir = None
        self.modified_text = None
        
        self.editor_area = EditorArea(on_file_status_change=self._on_file_status_change)
        self.image_pane = ImagePane(on_close=self.close_image_pane, main_app=self)
        self.taskbar = TaskBar(
            on_run=self.handle_run,
            on_open=self.open_file_dialog,
            on_new=self.create_new_file_dialog,
            on_save=self.save_current_file,
            on_close=self.close_current_tab,
            on_console=self.toggle_console
        )
        
        self.content_area = ft.Row(
            controls=[self.editor_area, self.image_pane],
            expand=True,
        )
        
        from ui.console_pane import ConsolePane
        self.console_pane = ConsolePane()
        
        self.content = ft.Column(
            controls=[
                self.taskbar,
                self.content_area,
                self.console_pane
            ],
            expand=True,
            spacing=0
        )
    
    def _on_file_status_change(self, has_files):
        """Callback for when file status changes in editor area"""
        if has_files:
            self.taskbar.enable_run_button()
        else:
            self.taskbar.disable_run_button()
    
    def is_file_loaded(self):
        """Check if a file is currently loaded in the editor"""
        return bool(self.editor_area.tabs.tabs)
    
    def handle_run(self, e):
        """Handle run button click - show image pane, console and trigger callback"""
        if not self.is_file_loaded():
            self.show_message("Please load or create a file before running.")
            return
        
        # Clear outputs from previous run
        print("Clearing outputs...")
        self.console_pane.clear()
        self.image_pane.clear()
        
        # Modify code for plot commands if present
        original_text = self.get_editor_text()

        control_cmd_text = get_text_between(original_text, ".control", ".endc")
        print(original_text)
        modified_text = "\nset hcopydevtype=svg\n"

        for cmd in control_cmd_text.splitlines():
            if cmd.strip().startswith("plot"):
                # Delete previous plotted image
                plot_dir = self.current_working_dir

                modified_text += cmd.strip().replace("plot", "hardcopy tmp/my_plot.svg ", 1) + "\n"
                modified_text += (f"wrdata tmp/simulation_results.csv"
                                  f"{cmd.strip().replace('plot', '')} \n")
            else:
                modified_text += cmd.strip() + "\n"

        self.modified_text = replace_text_between(original_text, ".control", ".endc", modified_text)

        print(self.modified_text)

        self.editor_area.tabs.tabs[self.editor_area.tabs.selected_index].content.controls[0].set_cursor_position(10)
        self.editor_area.tabs.tabs[self.editor_area.tabs.selected_index].content.controls[0].update()
        self.editor_area.tabs.tabs[self.editor_area.tabs.selected_index].content.controls[0].focus()
        print(self.editor_area.tabs.tabs[self.editor_area.tabs.selected_index].content.controls[0].cursor)
        
        self.show_image_pane(e)
        self.console_pane.show()
        if self.on_run_callback:
            self.on_run_callback(self)
        # Reset modified text after run
        self.modified_text = None
    
    def show_image_pane(self, e):
        """Show the image pane taking 50% of screen width"""
        if not self.is_file_loaded():
            self.show_message("Please load or create a file before opening the image pane.")
            return
        self.image_pane.show(int(self.page.width * 0.5))
        self.image_pane.update()
    
    def close_image_pane(self, e):
        """Close the image pane and expand editor"""
        self.image_pane.hide()
        self.image_pane.update()
    
    def update_image(self, image_path):
        """Update the image displayed in the image pane"""
        if not self.is_file_loaded():
            self.show_message("Please load or create a file before updating the image.")
            return
        self.image_pane.set_image(image_path)
    
    def update_console(self, header_text, console_text):
        """Update the console with header and output"""
        self.console_pane.set_output(header_text, console_text)
        self.console_pane.show()
    
    pass  # Console methods moved to ConsolePane class
    
    def toggle_console(self, e=None):
        """Toggle console visibility"""
        if not self.is_file_loaded():
            self.show_message("Please load or create a file before toggling the console.")
            return
        self.console_pane.toggle_visibility()
    
    def get_editor_text(self):
        """Get the current text from the active editor tab"""
        if self.modified_text is not None:
            return self.modified_text

        print(self.editor_area.get_current_tab_text())
        return self.editor_area.get_current_tab_text()
    
    def save_current_file(self, e=None):
        """Save the current tab's content to its original file"""
        import os
        content = self.editor_area.save_current_tab()
        if content is None:
            return
            
        # Get current tab filename
        if not self.editor_area.tabs.tabs:
            return
            
        current_tab = self.editor_area.tabs.tabs[self.editor_area.tabs.selected_index]
        filename = current_tab.text
        
        # Use the directory from the last file operation or current dir
        save_dir = self.current_working_dir if self.current_working_dir else os.getcwd()
        filepath = os.path.join(save_dir, filename)
        
        try:
            with open(filepath, 'w') as f:
                f.write(content)
            print(f"File saved to: {filepath}")
        except Exception as e:
            print(f"Error saving file: {e}")
    
    def close_current_tab(self, e=None):
        """Close the current tab"""
        self.editor_area.close_current_tab()
        self._save_session()  # Save session after closing tab
    
    def did_mount(self):
        """Called when control is added to the page"""
        super().did_mount()
        # Set up file pickers if provided
        if self.open_file_picker:
            self.open_file_picker.on_result = self._on_file_picked
        if self.save_file_picker:
            self.save_file_picker.on_result = self._on_save_result
        # Set initial run button state
        self._on_file_status_change(self.is_file_loaded())
        
        # Restore previous session after a brief delay to ensure page is ready
        if self.page:
            try:
                self.page.run_task(self._delayed_restore_session)
            except Exception as e:
                print(f"Could not schedule restore: {e}")
                # Fallback to direct restore
                self._restore_session()
    
    async def _delayed_restore_session(self):
        """Restore session after a brief delay to ensure page is ready"""
        import asyncio
        await asyncio.sleep(0.5)  # Increased delay to ensure page is ready
        self._restore_session()
    
    def _on_file_picked(self, e):
        """Handle file selection for opening"""
        if e.files:
            file_path = e.files[0].path
            file_name = e.files[0].name
            
            # Check if file is already open
            for tab in self.editor_area.tabs.tabs:
                if hasattr(tab, 'file_path') and tab.file_path == file_path:
                    # File already open, show message
                    self.show_message(f"File '{file_name}' is already open!")
                    return
            
            import os
            self.current_working_dir = os.path.dirname(file_path)
            self.editor_area.open_file(file_path, file_name)
            self._save_session()  # Save session after opening file
    
    def _on_save_result(self, e):
        """Handle file selection for saving new file"""
        if e.path:
            filename = e.path.split("/")[-1] if "/" in e.path else e.path
            self.editor_area.add_new_tab(filename)
            import os
            self.current_working_dir = os.path.dirname(e.path)
            try:
                with open(e.path, 'w') as f:
                    f.write("")
            except Exception as ex:
                print(f"Error creating file: {ex}")
    
    def open_file_dialog(self, e=None):
        """Show file picker to open an existing file"""
        if self.open_file_picker and self.page:
            self.open_file_picker.pick_files(
                allowed_extensions=["cir"],
                file_type=ft.FilePickerFileType.CUSTOM
            )
    
    def create_new_file_dialog(self, e=None):
        """Show wizard dialog for creating a new file"""
        self.wizard_data = {"type": None, "name": "circuit.cir", "location": self.current_working_dir or ""}
        
        self.name_field = ft.TextField(
            label="File Name",
            hint_text="Enter circuit file name",
            value="circuit.cir",
            border_color=ft.Colors.PRIMARY,
        )
        
        self.location_field = ft.TextField(
            label="Location",
            hint_text="Select save location",
            value=self.current_working_dir or "",
            read_only=True,
            border_color=ft.Colors.PRIMARY,
            suffix=ft.IconButton(
                icon=ft.Icons.FOLDER_OPEN,
                tooltip="Browse",
                on_click=lambda e: self._wizard_browse_location(wizard_dialog),
            )
        )
        
        self.type_dc = ft.Container(
            content=ft.Column([
                ft.Icon(ft.Icons.TRENDING_UP, size=30),
                ft.Text("DC Sweep", size=14, weight=ft.FontWeight.BOLD),
                ft.Text("Voltage/Current sweep analysis", size=12),
            ], alignment=ft.MainAxisAlignment.CENTER),
            padding=20,
            border=ft.border.all(2, ft.Colors.PRIMARY),
            border_radius=10,
            bgcolor=ft.Colors.PRIMARY_CONTAINER,
            on_click=lambda e: self._wizard_select_type("dc"),
            ink=True,
            expand=True,
        )
        
        self.type_transient = ft.Container(
            content=ft.Column([
                ft.Icon(ft.Icons.SCHEDULE, size=30),
                ft.Text("Transient", size=14, weight=ft.FontWeight.BOLD),
                ft.Text("Time domain analysis", size=12),
            ], alignment=ft.MainAxisAlignment.CENTER),
            padding=20,
            border=ft.border.all(2, ft.Colors.PRIMARY),
            border_radius=10,
            bgcolor=ft.Colors.PRIMARY_CONTAINER,
            on_click=lambda e: self._wizard_select_type("transient"),
            ink=True,
            expand=True,
        )
        
        wizard_dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Create New Circuit File"),
            content=ft.Container(
                width=500,
                content=ft.Column([
                    ft.Text("File Details", size=16, weight=ft.FontWeight.BOLD),
                    self.name_field,
                    self.location_field,
                    ft.Divider(),
                    ft.Text("Select Analysis Type:", size=16, weight=ft.FontWeight.BOLD),
                    ft.Row([self.type_dc, self.type_transient], spacing=20),
                ], spacing=10, tight=True),
                padding=10,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: self._close_wizard(wizard_dialog)),
                ft.TextButton("Create", on_click=lambda e: self._wizard_create_file(wizard_dialog)),
            ],
        )

        self.wizard_dialog = wizard_dialog
        
        self.page.dialog = wizard_dialog
        wizard_dialog.open = True
        self.page.update()
        self.page.open(wizard_dialog)
    
    def _wizard_select_type(self, analysis_type):
        """Handle analysis type selection"""
        self.wizard_data["type"] = analysis_type
        # Update visual feedback
        self.type_dc.border = ft.border.all(4 if analysis_type == "dc" else 2, ft.Colors.PRIMARY)
        self.type_transient.border = ft.border.all(4 if analysis_type == "transient" else 2, ft.Colors.PRIMARY)
        self.wizard_dialog.update()
    
    def _wizard_browse_location(self, wizard_dialog):
        """Browse for location in wizard"""
        def on_location_picked(e):
            if e.path:
                self.wizard_data["location"] = e.path
                self.location_field.value = e.path
                wizard_dialog.update()
        
        self.save_file_picker.on_result = on_location_picked
        self.save_file_picker.get_directory_path()
    
    def _wizard_create_file(self, wizard_dialog):
        """Create file from wizard data"""
        filename = self.name_field.value
        location = self.location_field.value
        
        if not filename:
            self.show_message("Please enter a filename")
            return
            
        if not self.wizard_data["type"]:
            self.show_message("Please select an analysis type")
            return
            
        if not location:
            self.show_message("Please select a save location")
            return
            
        if not filename.endswith(".cir"):
            filename += ".cir"
        
        filepath = os.path.join(location, filename)
        
        try:
            # Create template content based on analysis type
            template_content = self._get_analysis_template(self.wizard_data["type"])
            with open(filepath, 'w') as f:
                f.write(template_content)
            self.current_working_dir = location
            self.editor_area.add_new_tab(filename, template_content)
            self.show_message(f"File created: {filename}")
        except Exception as ex:
            self.show_message(f"Error creating file: {ex}")
        
        self._close_wizard(wizard_dialog)
    
    def _get_analysis_template(self, analysis_type):
        """Get template content for analysis type"""
        if analysis_type == "dc":
            return """* DC Sweep Analysis
* Title: DC Sweep Circuit

* Voltage source
V1 1 0 DC 5

* Resistor
R1 1 2 1k
R2 2 0 1k

* DC sweep command
.DC V1 0 5 0.1

.control
run
* Output commands
print V(2)
plot V(2)
.endc
.end
"""
        else:  # transient
            return """* Transient Analysis
* Title: Transient Circuit

* Voltage source
V1 1 0 PULSE(0 5 1m 1m 1m 5m 10m)

* RC circuit
R1 1 2 1k
C1 2 0 1u

* Transient analysis
.tran 0.1m 20m

.control
run
* Output commands
print V(2)
plot V(2)

.endc
.end
"""
    
    def _close_wizard(self, wizard_dialog):
        """Close the wizard dialog"""
        wizard_dialog.open = False
        self.page.update()
    
    def _save_session(self):
        """Save current session state to file"""
        import json
        import os

        print("restore")
        
        session_data = {
            "open_files": [],
            "current_working_dir": self.current_working_dir,
            "console_visible": False,
            "console_height": self.console_pane.height if self.console_pane.visible else 200,
            "image_pane_visible": False,
            "image_pane_width": self.image_pane.width if self.image_pane.visible else 300
        }
        
        # Collect open files
        for tab in self.editor_area.tabs.tabs:
            if hasattr(tab, 'file_path') and tab.file_path:
                session_data["open_files"].append({
                    "path": tab.file_path,
                    "name": tab.text
                })
        
        try:
            config_dir = os.path.expanduser("~/.ngspice-editor")
            os.makedirs(config_dir, exist_ok=True)
            session_file = os.path.join(config_dir, "session.json")
            
            print(f"Saving session with {len(session_data['open_files'])} files")
            with open(session_file, 'w') as f:
                json.dump(session_data, f, indent=2)
        except Exception as e:
            print(f"Could not save session: {e}")
    
    def _restore_session(self):
        """Restore previous session state from file"""
        import json
        import os
        
        try:
            config_dir = os.path.expanduser("~/.ngspice-editor")
            session_file = os.path.join(config_dir, "session.json")
            
            if not os.path.exists(session_file):
                return
                
            with open(session_file, 'r') as f:
                session_data = json.load(f)
            
            # Restore working directory
            if session_data.get("current_working_dir"):
                self.current_working_dir = session_data["current_working_dir"]
            
            # Restore open files
            files_to_open = session_data.get("open_files", [])
            print(f"Attempting to restore {len(files_to_open)} files")
            
            for file_info in files_to_open:
                if os.path.exists(file_info["path"]):
                    try:
                        with open(file_info["path"], 'r') as f:
                            content = f.read()
                        self.editor_area.open_file(file_info["path"], file_info["name"])
                        print(f"Restored: {file_info['path']}")
                    except Exception as e:
                        print(f"Could not open {file_info['path']}: {e}")
                else:
                    print(f"File not found: {file_info['path']}")
            
            # Restore console state
            if session_data.get("console_visible") and self.console_pane:
                self.console_pane.show(session_data.get("console_height", 200))
                print("Restored console")
            
            # Restore image pane state
            if session_data.get("image_pane_visible") and self.image_pane:
                self.image_pane.show(session_data.get("image_pane_width", 300))
                print("Restored image pane")
                
        except Exception as e:
            print(f"Could not restore session: {e}")
    
    def show_message(self, message):
        """Display a message to the user"""
        if self.page:
            snack_bar = ft.SnackBar(
                content=ft.Text(message),
                duration=3000
            )
            self.page.snack_bar = snack_bar
            snack_bar.open = True
            self.page.open(snack_bar)
            self.page.update()
