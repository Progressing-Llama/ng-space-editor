import flet as ft

from flet_textfield_extras import FletTextfieldExtras


def main(page: ft.Page):
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    def update(e):
        if e > 50:
            tf.set_cursor_position(5)
            tf.update()
        print(e, tf.get_cursor_position())

    tf = FletTextfieldExtras(
        tooltip="My new FletTextfieldExtras Control tooltip",
        value = "My new FletTextfieldExtras Flet Control",
        multiline=True,
        on_cursor_position_change=update,
    )

    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.PINK)

    page.add(
        ft.Container(height=150, width=300, alignment = ft.alignment.center, content=tf,),
    )


ft.app(main)
