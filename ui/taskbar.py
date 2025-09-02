import flet as ft


class TaskBar(ft.Container):
    def __init__(self, on_run, on_open, on_new, on_save, on_close, on_console):
        super().__init__()
        self.on_run = on_run
        self.on_open = on_open
        self.on_new = on_new
        self.on_save = on_save
        self.on_close = on_close
        self.on_console = on_console
        self.height = 50
        self.bgcolor = ft.Colors.PRIMARY_CONTAINER
        self.padding = ft.padding.only(left=10, top=5, bottom=5)
        
        self.run_button = ft.IconButton(
            icon=ft.Icons.PLAY_ARROW,
            tooltip="Run",
            on_click=self.on_run,
            style=ft.ButtonStyle(
                color=ft.Colors.ON_PRIMARY_CONTAINER,
            ),
            disabled=True  # Disabled by default until a file is loaded
        )
        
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
                icon=ft.Icons.SAVE,
                tooltip="Save",
                on_click=self.on_save,
                style=ft.ButtonStyle(
                    color=ft.Colors.ON_PRIMARY_CONTAINER,
                ),
            ),
            ft.IconButton(
                icon=ft.Icons.CLOSE,
                tooltip="Close Tab",
                on_click=self.on_close,
                style=ft.ButtonStyle(
                    color=ft.Colors.ON_PRIMARY_CONTAINER,
                ),
            ),
            ft.IconButton(
                icon=ft.Icons.TERMINAL,
                tooltip="Toggle Console",
                on_click=self.on_console,
                style=ft.ButtonStyle(
                    color=ft.Colors.ON_PRIMARY_CONTAINER,
                ),
            ),
            self.run_button,
        ], alignment=ft.MainAxisAlignment.START)
    
    def enable_run_button(self):
        """Enable the run button when a file is loaded"""
        self.run_button.disabled = False
        self.update()
    
    def disable_run_button(self):
        """Disable the run button when no file is loaded"""
        self.run_button.disabled = True
        self.update()
