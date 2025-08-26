import flet as ft


class TaskBar(ft.Container):
    def __init__(self, on_run, on_open, on_new):
        super().__init__()
        self.on_run = on_run
        self.on_open = on_open
        self.on_new = on_new
        self.height = 50
        self.bgcolor = ft.Colors.PRIMARY_CONTAINER
        self.padding = ft.padding.only(left=10, top=5, bottom=5)
        
        self.content = ft.Row([
            ft.IconButton(
                icon=ft.Icons.FOLDER_OPEN,
                tooltip="Open File",
                on_click=self.on_open,
                style=ft.ButtonStyle(
                    color=ft.Colors.ON_PRIMARY_CONTAINER,
                ),
            ),
            ft.IconButton(
                icon=ft.Icons.ADD,
                tooltip="New File",
                on_click=self.on_new,
                style=ft.ButtonStyle(
                    color=ft.Colors.ON_PRIMARY_CONTAINER,
                ),
            ),
            ft.IconButton(
                icon=ft.Icons.PLAY_ARROW,
                tooltip="Run",
                on_click=self.on_run,
                style=ft.ButtonStyle(
                    color=ft.Colors.ON_PRIMARY_CONTAINER,
                ),
            ),
        ], alignment=ft.MainAxisAlignment.START)
