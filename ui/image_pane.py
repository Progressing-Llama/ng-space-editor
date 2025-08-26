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
        
        self.console_header = ft.Text("", size=12, weight=ft.FontWeight.BOLD)
        self.console_output = ft.TextField(
            value="",
            multiline=True,
            expand=True,
            read_only=True,
            border_color=ft.Colors.OUTLINE,
            bgcolor=ft.Colors.SURFACE_VARIANT,
            text_style=ft.TextStyle(font_family="monospace"),
            min_lines=5,
            max_lines=10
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
            self.image_control,
            ft.Divider(),
            self.console_header,
            self.console_output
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
    
    def update_console(self, header_text, console_text):
        """Update the console with header and output"""
        self.console_header.value = header_text
        self.console_output.value = console_text
        self.update()
