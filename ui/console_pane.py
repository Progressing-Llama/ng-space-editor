import flet as ft


class ConsolePane(ft.Container):
    def __init__(self, on_close=None):
        super().__init__()
        self.on_close = on_close
        self.height = 0
        self.visible = False
        self.bgcolor = ft.Colors.SURFACE_CONTAINER_HIGHEST
        self.border = ft.border.all(2, ft.Colors.OUTLINE)
        self.margin = 0
        self.min_height = 100
        
        # Resize handle state
        self.is_resizing = False
        self.resize_start_y = 0
        self.resize_start_height = 0
        
        self.console_header = ft.Text("", size=12, weight=ft.FontWeight.BOLD)
        self.console_output = ft.TextField(
            value="",
            multiline=True,
            expand=True,
            read_only=True,
            border_color=ft.Colors.OUTLINE,
            bgcolor=ft.Colors.SURFACE,
            text_style=ft.TextStyle(font_family="monospace"),
        )
        
        # Resize handle
        self.resize_handle = ft.GestureDetector(
            mouse_cursor=ft.MouseCursor.RESIZE_UP,
            on_pan_start=self._on_resize_start,
            on_pan_update=self._on_resize_update,
            on_pan_end=self._on_resize_end,
            content=ft.Container(
                width=None,
                height=4,
                bgcolor=ft.Colors.TRANSPARENT,
                on_hover=self._on_handle_hover,
            )
        )
        
        self.content = ft.Column([
            self.resize_handle,
            ft.Container(
                content=ft.Column([
                    ft.Divider(height=1),
                    self.console_header,
                    ft.Container(
                        content=self.console_output,
                        padding=ft.padding.symmetric(horizontal=10),
                        expand=True
                    )
                ], expand=True),
                padding=ft.padding.only(top=5),
                expand=True
            )
        ], expand=True)
    
    def show(self, height=200):
        """Show the console pane with specified height"""
        if self.page:
            max_height = (self.page.window.height - 50) // 2
        else:
            max_height = 300
        self.height = min(height, max_height)
        self.visible = True
        self.update()
    
    def hide(self):
        """Hide the console pane"""
        self.height = 0
        self.visible = False
        self.update()
    
    def set_output(self, header_text, console_text):
        """Update the console content"""
        self.console_header.value = header_text
        self.console_output.value = console_text
        self.update()
    
    def clear(self):
        """Clear the console content"""
        self.console_output.value = ""
        self.update()
    
    def _on_handle_hover(self, e):
        """Handle hover on console resize handle"""
        if self.is_resizing:
            return
            
        if e.data == "true":
            self.resize_handle.content.bgcolor = "#1f1f1f4d"  # 30% opacity
        else:
            self.resize_handle.content.bgcolor = ft.Colors.TRANSPARENT
        self.resize_handle.update()
    
    def _on_resize_start(self, e):
        """Start console resize operation"""
        self.is_resizing = True
        self.resize_start_y = e.local_y
        self.resize_start_height = self.height
        self.resize_handle.content.bgcolor = "#1f1f1f80"  # 50% opacity
        self.resize_handle.update()
    
    def _on_resize_update(self, e):
        """Update console height during resize"""
        if not self.is_resizing:
            return
            
        delta_y = e.local_y - self.resize_start_y
        new_height = self.resize_start_height - delta_y
        
        # Calculate max height as half of available space (window height - toolbar height)
        if self.page:
            max_height = (self.page.window.height - 50) // 2  # 50px for toolbar
        else:
            max_height = 300
            
        new_height = max(self.min_height, min(new_height, max_height))
        
        self.height = new_height
        self.update()
    
    def _on_resize_end(self, e):
        """End console resize operation"""
        self.is_resizing = False
        self.resize_handle.content.bgcolor = ft.Colors.TRANSPARENT
        self.resize_handle.update()
    
    def toggle_visibility(self):
        """Toggle console visibility"""
        self.visible = not self.visible
        if self.visible and self.height == 0:
            self.show()
        elif not self.visible:
            self.hide()
