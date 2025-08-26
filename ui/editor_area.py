import flet as ft


class EditorArea(ft.Container):
    def __init__(self):
        super().__init__()
        self.expand = True
        
        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[],
            expand=True,
        )
        
        self.content = self.tabs
    
    def did_mount(self):
        """Called when control is added to the page"""
        super().did_mount()
        if not self.tabs.tabs:
            self.add_new_tab("Untitled")
    
    def add_new_tab(self, filename, content=""):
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
        self.tabs.tabs.append(new_tab)
        self.tabs.selected_index = len(self.tabs.tabs) - 1
        if self.page:  # Only update if control is already mounted
            self.update()
    
    def open_file(self, filepath, filename):
        """Open a file in a new tab"""
        try:
            with open(filepath, 'r') as f:
                content = f.read()
            self.add_new_tab(filename, content)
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
