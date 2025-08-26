import flet as ft


class ImagePane(ft.Container):
    def __init__(self, on_close):
        super().__init__()
        self.on_close = on_close
        self.width = 0
        self.visible = False
        self.bgcolor = ft.colors.SURFACE_VARIANT
        self.padding = 10
        
        self.content = ft.Column([
            ft.Row([
                ft.Text("Image Viewer", size=16, weight=ft.FontWeight.BOLD),
                ft.IconButton(
                    icon=ft.icons.CLOSE,
                    on_click=self.on_close,
                    tooltip="Close image pane"
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(
                content=ft.Text("No image loaded", color=ft.colors.GREY_400),
                alignment=ft.alignment.center,
                expand=True,
            )
        ])
    
    def show(self, width):
        """Show the image pane with specified width"""
        self.width = width
        self.visible = True
    
    def hide(self):
        """Hide the image pane"""
        self.width = 0
        self.visible = False
