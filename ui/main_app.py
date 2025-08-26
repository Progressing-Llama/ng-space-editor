import flet as ft
from ui.taskbar import TaskBar
from ui.editor_area import EditorArea
from ui.image_pane import ImagePane


class MainApp(ft.Container):
    def __init__(self, on_run_callback=None):
        super().__init__()
        self.expand = True
        self.on_run_callback = on_run_callback
        
        self.editor_area = EditorArea()
        self.image_pane = ImagePane(on_close=self.close_image_pane)
        self.taskbar = TaskBar(on_run=self.handle_run)
        
        self.content_area = ft.Row(
            controls=[self.editor_area, self.image_pane],
            expand=True,
        )
        
        self.content = ft.Column(
            controls=[self.taskbar, self.content_area],
            expand=True,
        )
    
    def handle_run(self, e):
        """Handle run button click - show image pane and trigger callback"""
        self.show_image_pane(e)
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
    
    def get_editor_text(self):
        """Get the current text from the active editor tab"""
        # Get the active tab's text field
        active_tab = self.editor_area.tabs.tabs[self.editor_area.tabs.selected_index]
        text_field = active_tab.content
        return text_field.value if hasattr(text_field, 'value') else ""
