import flet as ft


class ImagePane(ft.Container):
    def __init__(self, on_close):
        super().__init__()
        self.on_close = on_close
        self.width = 0
        self.visible = False
        self.bgcolor = ft.Colors.SURFACE
        self.padding = 10
        
        self.image_control = ft.Container(
            content=ft.Text("No image loaded", color=ft.Colors.GREY),
            alignment=ft.alignment.center,
            expand=True,
        )
        
        self.content = ft.Column([
            ft.Row([
                ft.Text("Image Viewer", size=16, weight=ft.FontWeight.BOLD),
                ft.IconButton(
                    icon=ft.Icons.CLOSE,
                    on_click=self.on_close,
                    tooltip="Close image pane"
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            self.image_control
        ])
    
    def show(self, width):
        """Show the image pane with specified width"""
        self.width = width
        self.visible = True
    
    def hide(self):
        """Hide the image pane"""
        self.width = 0
        self.visible = False
    
    def set_image(self, image_path):
        """Update the image displayed in the pane"""
        self.image_control.content = ft.Image(
            src=image_path,
            width=self.width - 20,
            height=None,
            fit=ft.ImageFit.CONTAIN,
        )
        self.update()
    
    
