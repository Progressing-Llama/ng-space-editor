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
                ft.Row([
                    ft.IconButton(
                        icon=ft.Icons.DOWNLOAD,
                        on_click=self.save_image,
                        tooltip="Save Image"
                    ),
                    ft.IconButton(
                        icon=ft.Icons.CLOSE,
                        on_click=self.on_close,
                        tooltip="Close image pane"
                    ),
                ])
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
        self.current_image_path = image_path
        self.image_control.content = ft.Image(
            src=image_path,
            width=self.width - 20,
            height=None,
            fit=ft.ImageFit.CONTAIN,
        )
        self.update()
    
    def save_image(self, e):
        """Save the currently displayed image to a file"""
        if not hasattr(self, 'current_image_path') or not self.current_image_path:
            return
            
        def on_save_result(e):
            if e.path:
                try:
                    import shutil
                    import os
                    
                    # Check if saving as PNG and source is SVG
                    if e.path.lower().endswith('.png') and self.current_image_path.lower().endswith('.svg'):
                        try:
                            import cairosvg
                            cairosvg.svg2png(url=self.current_image_path, write_to=e.path)
                            print(f"Image converted from SVG to PNG and saved to: {e.path}")
                        except ImportError:
                            print("cairosvg not installed. Please install with: pip install cairosvg")
                            shutil.copy2(self.current_image_path, e.path)
                            print(f"SVG saved as-is to: {e.path}")
                        except Exception as ex:
                            print(f"Error converting SVG to PNG: {ex}")
                            shutil.copy2(self.current_image_path, e.path)
                            print(f"SVG saved as-is to: {e.path}")
                    else:
                        # Direct copy for same format or non-SVG sources
                        shutil.copy2(self.current_image_path, e.path)
                        print(f"Image saved to: {e.path}")
                        
                except Exception as ex:
                    print(f"Error saving image: {ex}")
        
        # Use the page's save file picker
        if self.page and hasattr(self.page, 'save_file_picker'):
            self.page.save_file_picker.on_result = on_save_result
            self.page.save_file_picker.save_file(
                file_name="my_plot.png",
                allowed_extensions=["svg", "png", "jpg", "jpeg"],
                file_type=ft.FilePickerFileType.CUSTOM
            )
    
    
