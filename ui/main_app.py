import flet as ft
from ui.taskbar import TaskBar
from ui.editor_area import EditorArea
from ui.image_pane import ImagePane


class MainApp(ft.UserControl):
    def __init__(self):
        super().__init__()
        self.taskbar = None
        self.editor_area = None
        self.image_pane = None
        
    def build(self):
        self.editor_area = EditorArea()
        self.image_pane = ImagePane(on_close=self.close_image_pane)
        self.taskbar = TaskBar(on_run=self.show_image_pane)
        
        self.content_area = ft.Row(
            controls=[self.editor_area, self.image_pane],
            expand=True,
        )
        
        return ft.Column(
            controls=[self.taskbar, self.content_area],
            expand=True,
        )
    
    def show_image_pane(self, e):
        """Show the image pane taking 50% of screen width"""
        self.image_pane.show(int(self.page.window_width * 0.5))
        self.update()
    
    def close_image_pane(self, e):
        """Close the image pane and expand editor"""
        self.image_pane.hide()
        self.update()
