import flet as ft


class EditorArea(ft.Container):
    def __init__(self):
        super().__init__()
        self.expand = True
        
        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[
                ft.Tab(
                    text="Untitled",
                    content=ft.TextField(
                        multiline=True,
                        expand=True,
                        border_color=ft.colors.TRANSPARENT,
                        content_padding=10,
                    )
                ),
            ],
            expand=True,
        )
        
        self.content = self.tabs
