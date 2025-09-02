import flet as ft
from ui.taskbar import TaskBar
from ui.editor_area import EditorArea
from ui.image_pane import ImagePane

import os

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
        self.image_pane = ImagePane(on_close=self.close_image_pane)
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
        
        self.console_header = ft.Text("", size=12, weight=ft.FontWeight.BOLD)
        self.console_output = ft.TextField(
            value="",
            multiline=True,
            expand=True,
            read_only=True,
            border_color=ft.Colors.OUTLINE,
            bgcolor=ft.Colors.SURFACE,
            text_style=ft.TextStyle(font_family="monospace"),
        )
        
        # Resize handle for console
        self.console_resize_handle = ft.GestureDetector(
            mouse_cursor=ft.MouseCursor.RESIZE_UP,
            on_pan_start=self._on_console_resize_start,
            on_pan_update=self._on_console_resize_update,
            on_pan_end=self._on_console_resize_end,
            content=ft.Container(
                width=None,
                height=4,
                bgcolor=ft.Colors.TRANSPARENT,
                on_hover=self._on_console_handle_hover,
            )
        )
        
        self.console_container = ft.Container(
            content=ft.Column([
                self.console_resize_handle,
                ft.Container(
                    content=ft.Column([
                        ft.Divider(height=1),
                        self.console_header,
                        ft.Container(
                            content=self.console_output,
                            padding=ft.padding.symmetric(horizontal=10),
                            expand=True
                        )
                    ], expand=True),
                    padding=ft.padding.only(top=5),
                    expand=True
                )
            ], expand=True),
            visible=False,  # Console closed by default
            height=200,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            border=ft.border.all(2, ft.Colors.OUTLINE),
            margin=0
        )
        
        self.content = ft.Column(
            controls=[
                self.taskbar,
                self.content_area,
                self.console_container
            ],
            expand=True,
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
        # Modify code for plot commands if present
        original_text = self.get_editor_text()
        if ".plot" in original_text:
            # Delete previous plotted image
            plot_dir = self.current_working_dir or os.getcwd()
            plot_path = os.path.join(plot_dir, "my_plot.svg")
            if os.path.exists(plot_path):
                os.remove(plot_path)
            # Clear the image pane
            self.image_pane.set_image(None)
            modified_text = "set hcopydevtype=svg\n" + original_text.replace(".plot", "hardcopy my_plot.svg")
            self.modified_text = modified_text
        self.show_image_pane(e)
        self.console_container.visible = True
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
        self.console_header.value = header_text
        self.console_output.value = console_text
        self.console_container.visible = True
        self.update()
    
    def _on_console_handle_hover(self, e):
        """Handle hover on console resize handle"""
        if hasattr(self, 'is_console_resizing') and self.is_console_resizing:
            return
            
        if e.data == "true":
            self.console_resize_handle.content.bgcolor = "#1f1f1f4d"  # 30% opacity
        else:
            self.console_resize_handle.content.bgcolor = ft.Colors.TRANSPARENT
        self.console_resize_handle.update()
    
    def _on_console_resize_start(self, e):
        """Start console resize operation"""
        self.is_console_resizing = True
        self.resize_start_y = e.local_y
        self.resize_start_height = self.console_container.height
        self.console_resize_handle.content.bgcolor = "#1f1f1f80"  # 50% opacity
        self.console_resize_handle.update()
    
    def _on_console_resize_update(self, e):
        """Update console height during resize"""
        if not hasattr(self, 'is_console_resizing') or not self.is_console_resizing:
            return
            
        delta_y = e.local_y - self.resize_start_y
        new_height = self.resize_start_height - delta_y
        
        # Calculate max height as half of available space (window height - toolbar height)
        if self.page:
            max_height = (self.page.window.height - 50) // 2  # 50px for toolbar
        else:
            max_height = 300
            
        new_height = max(100, min(new_height, max_height))
        
        self.console_container.height = new_height
        self.update()
    
    def _on_console_resize_end(self, e):
        """End console resize operation"""
        self.is_console_resizing = False
        self.console_resize_handle.content.bgcolor = ft.Colors.TRANSPARENT
        self.console_resize_handle.update()
    
    def toggle_console(self, e=None):
        """Toggle console visibility"""
        if not self.is_file_loaded():
            self.show_message("Please load or create a file before toggling the console.")
            return
        self.console_container.visible = not self.console_container.visible
        # Reset height when showing, respecting max height
        if self.console_container.visible:
            if self.page:
                max_height = (self.page.window.height - 50) // 2
            else:
                max_height = 300
            self.console_container.height = min(200, max_height)
        self.update()
    
    def get_editor_text(self):
        """Get the current text from the active editor tab"""
        if self.modified_text is not None:
            return self.modified_text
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
    
    def _on_file_picked(self, e):
        """Handle file selection for opening"""
        if e.files:
            file_path = e.files[0].path
            file_name = e.files[0].name
            
            # Check if file is already open
            for tab in self.editor_area.tabs.tabs:
                if tab.text == file_name:
                    # File already open, show message
                    self.show_message(f"File '{file_name}' is already open!")
                    return
            
            import os
            self.current_working_dir = os.path.dirname(file_path)
            self.editor_area.open_file(file_path, file_name)
    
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

* Output commands
.print DC V(2)
.plot DC V(2)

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

* Output commands
.print TRAN V(2)
.plot TRAN V(2)

.end
"""
    
    def _close_wizard(self, wizard_dialog):
        """Close the wizard dialog"""
        wizard_dialog.open = False
        self.page.update()
    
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
