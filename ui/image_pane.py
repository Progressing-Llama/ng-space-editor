import flet as ft


class ImagePane(ft.Container):
    def __init__(self, on_close):
        super().__init__()
        self.on_close = on_close
        self.width = 0
        self.visible = False
        self.bgcolor = ft.Colors.SECONDARY_CONTAINER
        self.min_width = 200
        self.max_width = 800
        self.border = ft.border.only(top=ft.border.BorderSide(1, ft.Colors.OUTLINE),
                                     left=ft.border.BorderSide(1, ft.Colors.OUTLINE),
                                     right=ft.border.BorderSide(1, ft.Colors.OUTLINE))
        self.margin = 0
        
        # Resize handle state
        self.is_resizing = False
        self.resize_start_x = 0
        self.resize_start_width = 0
        
        self.image_control = ft.Container(
            content=ft.Text("No image loaded", color=ft.Colors.ON_SURFACE),
            alignment=ft.alignment.center,
            expand=True,
        )
        
        # Resize handle positioned on the left edge
        self.resize_handle = ft.GestureDetector(
            mouse_cursor=ft.MouseCursor.RESIZE_LEFT,
            on_pan_start=self._on_resize_start,
            on_pan_update=self._on_resize_update,
            on_pan_end=self._on_resize_end,
            content=ft.Container(
                width=4,
                height=None,
                bgcolor=ft.Colors.TRANSPARENT,
                on_hover=self._on_handle_hover,
                margin=ft.margin.only(left=-1)  # Position on left edge
            )
        )
        
        self.main_content = ft.Column([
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
        
        self.content = ft.Row([
            self.resize_handle,
            ft.Container(content=self.main_content, expand=True, padding=10)
        ], spacing=0)
    
    def show(self, width):
        """Show the image pane with specified width"""
        self.width = max(self.min_width, min(width, self.max_width))
        self.visible = True
        self.update()
    
    def hide(self):
        """Hide the image pane"""
        self.width = 0
        self.visible = False
        self.update()
    
    def set_image(self, image_path):
        """Update the image displayed in the pane"""
        self.current_image_path = image_path
        self.image_control.content = ft.Image(
            src=image_path,
            width=self.width - 30,  # Adjust for padding and resize handle
            height=None,
            fit=ft.ImageFit.CONTAIN,
        )
        self.update()
    
    def _on_handle_hover(self, e):
        """Handle hover on resize handle"""
        if self.is_resizing:
            return
            
        if e.data == "true":
            self.resize_handle.content.bgcolor = "#1f1f1f4d"  # 30% opacity of PRIMARY
        else:
            self.resize_handle.content.bgcolor = ft.Colors.TRANSPARENT
        self.resize_handle.update()
    
    def _on_resize_start(self, e):
        """Start resize operation"""
        self.is_resizing = True
        self.resize_start_x = e.local_x
        self.resize_start_width = self.width
        self.resize_handle.content.bgcolor = "#1f1f1f80"  # 50% opacity of PRIMARY
        self.resize_handle.update()
    
    def _on_resize_update(self, e):
        """Update size during resize"""
        if not self.is_resizing:
            return
            
        delta_x = e.local_x - self.resize_start_x
        new_width = self.resize_start_width - delta_x
        new_width = max(self.min_width, min(new_width, self.max_width))
        
        self.width = new_width
        
        # Update image width
        if hasattr(self, 'current_image_path') and self.current_image_path:
            self.image_control.content.width = self.width - 30
        
        self.update()
    
    def _on_resize_end(self, e):
        """End resize operation"""
        self.is_resizing = False
        self.resize_handle.content.bgcolor = ft.Colors.TRANSPARENT
        self.resize_handle.update()
    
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
    
    
