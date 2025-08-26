import flet as ft
from ui.taskbar import TaskBar
from ui.editor_area import EditorArea
from ui.image_pane import ImagePane


class MainApp(ft.Container):
    def __init__(self, on_run_callback=None, open_file_picker=None, save_file_picker=None):
        super().__init__()
        self.expand = True
        self.on_run_callback = on_run_callback
        self.open_file_picker = open_file_picker
        self.save_file_picker = save_file_picker
        self.current_working_dir = None
        
        self.editor_area = EditorArea()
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
            min_lines=5,
            max_lines=10
        )
        
        self.console_container = ft.Container(
            content=ft.Column([
                ft.Divider(height=1),
                self.console_header,
                ft.Container(
                    content=self.console_output,
                    height=200,
                    padding=ft.padding.symmetric(horizontal=10)
                )
            ]),
            visible=False  # Console closed by default
        )
        
        self.content = ft.Column(
            controls=[
                self.taskbar,
                self.content_area,
                self.console_container
            ],
            expand=True,
        )
    
    def handle_run(self, e):
        """Handle run button click - show image pane, console and trigger callback"""
        self.show_image_pane(e)
        self.console_container.visible = True
        if self.on_run_callback:
            self.on_run_callback(self)
    
    def show_image_pane(self, e):
        """Show the image pane taking 50% of screen width"""
        self.image_pane.show(int(self.page.width * 0.5))
        self.image_pane.update()
    
    def close_image_pane(self, e):
        """Close the image pane and expand editor"""
        self.image_pane.hide()
        self.image_pane.update()
    
    def update_image(self, image_path):
        """Update the image displayed in the image pane"""
        self.image_pane.set_image(image_path)
    
    def update_console(self, header_text, console_text):
        """Update the console with header and output"""
        self.console_header.value = header_text
        self.console_output.value = console_text
        self.console_container.visible = True
        self.update()
    
    def toggle_console(self, e=None):
        """Toggle console visibility"""
        self.console_container.visible = not self.console_container.visible
        self.update()
    
    def get_editor_text(self):
        """Get the current text from the active editor tab"""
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
        """Show dialog to create a new file"""
        if self.save_file_picker and self.page:
            self.save_file_picker.save_file(
                allowed_extensions=["cir"],
                file_type=ft.FilePickerFileType.CUSTOM,
                file_name="circuit.cir"
            )
    
    def show_message(self, message):
        """Display a message to the user"""
        if self.page:
            snack_bar = ft.SnackBar(
                content=ft.Text(message),
                duration=3000
            )
            self.page.snack_bar = snack_bar
            snack_bar.open = True
            self.page.update()
