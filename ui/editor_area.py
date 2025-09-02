import flet as ft


class EditorArea(ft.Container):
    def __init__(self, on_file_status_change=None):
        super().__init__()
        self.expand = True
        self.on_file_status_change = on_file_status_change
        
        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[],
            expand=True,
        )
        
        self.welcome_message = ft.Container(
            content=ft.Column([
                ft.Text("No files open", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Create a new file or open an existing one to get started", size=16),
            ], alignment=ft.MainAxisAlignment.CENTER),
            alignment=ft.alignment.center,
            expand=True,
            visible=True
        )
        
        self.content_area = ft.Stack([
            self.welcome_message,
            self.tabs
        ], expand=True)
        
        self.content = self.content_area
    
    def did_mount(self):
        """Called when control is added to the page"""
        super().did_mount()
    
    def add_new_tab(self, filename, content="", file_path=None):
        """Add a new tab with the given filename and content"""
        new_tab = ft.Tab(
            text=filename,
            content=ft.TextField(
                value=content,
                multiline=True,
                expand=True,
                border_color=ft.Colors.TRANSPARENT,
                content_padding=10,
            )
        )
        new_tab.file_path = file_path  # Store file path for session restore
        self.tabs.tabs.append(new_tab)
        self.tabs.selected_index = len(self.tabs.tabs) - 1
        self.welcome_message.visible = False
        self.tabs.visible = True
        if self.page:  # Only update if control is already mounted
            self.update()
        if self.on_file_status_change:
            self.on_file_status_change(bool(self.tabs.tabs))
    
    def open_file(self, filepath, filename):
        """Open a file in a new tab"""
        try:
            with open(filepath, 'r') as f:
                content = f.read()
            self.add_new_tab(filename, content, file_path=filepath)
        except Exception as e:
            print(f"Error opening file: {e}")
    
    def save_current_tab(self, filepath):
        """Save the current tab's content to file"""
        if self.tabs.tabs:
            active_tab = self.tabs.tabs[self.tabs.selected_index]
            text_field = active_tab.content
            if hasattr(text_field, 'value'):
                try:
                    with open(filepath, 'w') as f:
                        f.write(text_field.value)
                    return True
                except Exception as e:
                    print(f"Error saving file: {e}")
                    return False
        return False
    
    def get_current_tab_text(self):
        """Get text from current tab"""
        if self.tabs.tabs:
            active_tab = self.tabs.tabs[self.tabs.selected_index]
            text_field = active_tab.content
            return text_field.value if hasattr(text_field, 'value') else ""
        return ""
    
    def close_current_tab(self):
        """Close the currently active tab"""
        if self.tabs.tabs:
            current_index = self.tabs.selected_index
            self.tabs.tabs.pop(current_index)
            
            if self.tabs.tabs:
                # Select the previous tab or first tab
                new_index = max(0, current_index - 1)
                self.tabs.selected_index = new_index
            else:
                # No tabs left, show welcome message
                self.welcome_message.visible = True
                self.tabs.visible = False
            
            if self.page:
                self.update()
            if self.on_file_status_change:
                self.on_file_status_change(bool(self.tabs.tabs))
    
    def save_current_tab(self):
        """Save the current tab's content"""
        if not self.tabs.tabs:
            return None
            
        active_tab = self.tabs.tabs[self.tabs.selected_index]
        text_field = active_tab.content
        
        if hasattr(text_field, 'value'):
            return text_field.value
        return None
