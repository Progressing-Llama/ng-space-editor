import flet as ft


class TaskBar(ft.Container):
    def __init__(self, on_run):
        super().__init__()
        self.on_run = on_run
        self.height = 50
        self.bgcolor = ft.Colors.SURFACE
        self.padding = ft.padding.only(left=10, top=5, bottom=5)
        
        self.content = ft.Row([
            ft.IconButton(
                icon=ft.Icons.PLAY_ARROW,
                tooltip="Run",
                on_click=self.on_run,
                style=ft.ButtonStyle(
                    color=ft.Colors.PRIMARY,
                ),
            ),
        ], alignment=ft.MainAxisAlignment.START)
