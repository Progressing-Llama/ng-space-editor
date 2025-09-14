import math
import traceback

import flet as ft
from flet import LineChart, LineChartData, LineChartDataPoint


class ImagePane(ft.Container):
    def __init__(self, on_close, main_app=None):
        super().__init__()
        self.on_close = on_close
        self.main_app = main_app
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
        
        # Plot stack (chart + labels)
        self.plot_stack = ft.Stack([
            ft.Container(
                content=ft.Text("No simulation data available", color=ft.Colors.ON_SURFACE),
                alignment=ft.alignment.center,
                expand=True,
            )
        ])
        
        self.plotly_control = ft.Container(
            content=self.plot_stack,
            expand=True,
            visible=False
        )
        
        # Toggle switch for image/plot view
        self.view_toggle = ft.Switch(
            label="Show Plot",
            value=False,
            on_change=self._toggle_view
        )
        
        # Main content column (without resize handle yet)
        self.main_content = ft.Column([
            ft.Row([
                ft.Text("Image Viewer", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([
                    self.view_toggle,
                    ft.IconButton(
                        icon=ft.Icons.INFO,
                        on_click=self.show_info_dialog,
                        tooltip="Show info"
                    ),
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
            self.image_control,
            self.plotly_control
        ])
        
        # Resize handle – created **after** all methods exist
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
        
        # Final content assembly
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
    
    def _toggle_view(self, e):
        """Toggle between image view and plotly view"""
        show_plot = e.control.value
        
        if show_plot:
            self.image_control.visible = False
            self.plotly_control.visible = True
            self._load_plotly_data()
        else:
            self.image_control.visible = True
            self.plotly_control.visible = False
        
        self.update()
    
    def _load_plotly_data(self):
        """Load and display simulation data from CSV file using Flet LineChart"""
        import os
        
        try:
            # Look for simulation_results.csv in the working directory from main app
            working_dir = os.path.join(os.getcwd(), "tmp")
            csv_path = os.path.join(working_dir, "simulation_results.csv")
            if not os.path.exists(csv_path):
                self.plot_stack.controls[0].content = ft.Text(
                    "No simulation_results.csv found in working directory", 
                    color=ft.Colors.ON_SURFACE
                )
                return
            
            # Read CSV data - handle space-delimited format
            try:
                import pandas as pd
                df = pd.read_csv(csv_path, delim_whitespace=True, header=None)
                
                # Ensure we have numeric data
                df = df.apply(pd.to_numeric, errors='coerce').dropna()
                
                if len(df.columns) < 2:
                    raise ValueError("Need at least 2 columns for plotting")
                
                # Create data series for LineChart
                x_data = df.iloc[:, 0].values
                y_columns = df.columns[1:]
                
                data_series = []
                colors = [ft.Colors.CYAN, ft.Colors.PINK, ft.Colors.LIGHT_GREEN, ft.Colors.ORANGE]
                
                # Compute Y-axis min/max across all Y columns only
                y_min = float(df.iloc[:, 1:].min().min())
                y_max = float(df.iloc[:, 1:].max().max())
                
                # Calculate axis ranges with padding
                y_range = y_max - y_min
                y_padding = max(y_range * 0.1, 0.1)  # Ensure minimum padding
                axis_padding_factor = 1.2
                axis_padding_y = axis_padding_factor * y_padding
                
                x_min = float(x_data.min())
                x_max = float(x_data.max())
                x_range = x_max - x_min
                x_padding = max(x_range * 0.10, 0.1)  # Updated to 10%
                axis_padding_x = axis_padding_factor * x_padding
                
                # Build bottom axis (X) – tick labels
                x_ticks, ux, xstep = self._make_axis_ticks(x_min - x_padding, x_max + x_padding)
                bottom_axis = ft.ChartAxis(
                    title_size=30,
                    title=ft.Container(ft.Text(f"x{ux}"), margin=ft.margin.only(left=0)),
                    labels_interval=1,
                    labels=[ft.ChartAxisLabel(value=t, label=ft.Container(
                        ft.Text(
                            str(int(t)),
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.with_opacity(0.5, ft.Colors.ON_SURFACE),
                        ),
                        margin=ft.margin.only(top=0),
                    )) for t in x_ticks],
                    show_labels=True,
                )
                
                # Build left axis (Y) – tick labels
                y_ticks, uy, ystep = self._make_axis_ticks((y_min - y_padding), (y_max + y_padding))
                left_axis = ft.ChartAxis(
                    title_size=30,
                    title=ft.Container(ft.Text(f"x{uy}"), margin=ft.margin.only(left=0)),
                    labels_interval=1,
                    labels=[ft.ChartAxisLabel(value=t, label=ft.Container(
                        ft.Text(
                            str(int(t)),
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.with_opacity(0.5, ft.Colors.ON_SURFACE),
                            expand=True,
                        ),
                        margin=ft.margin.only(top=0), expand=True,
                    )) for t in y_ticks],
                    show_labels=True,
                )

                for i, col in enumerate(y_columns):
                    if i < len(df.columns) - 1:
                        y_data = df.iloc[:, i + 1].values
                        data_points = [
                            ft.LineChartDataPoint(float(x)/ux, float(y)/uy)
                            for x, y in zip(x_data, y_data)
                            if not pd.isna(x) and not pd.isna(y)
                        ]

                        if data_points:
                            data_series.append(
                                ft.LineChartData(
                                    data_points=data_points,
                                    stroke_width=3,
                                    color=colors[i % len(colors)],
                                    curved=True,
                                    stroke_cap_round=True,
                                )
                            )

                if not data_series:
                    raise ValueError("No valid data for plotting")

                # Calculate axis ranges with padding
                x_data /= ux
                df.iloc[:, 1:1+len(y_columns)] /= ux

                y_min /= uy
                y_max /= uy
                y_range /= uy
                y_padding /= uy
                axis_padding_y /= uy

                x_min /= ux
                x_max /= ux
                x_range /= ux
                x_padding /= ux
                axis_padding_x /= ux
                
                # Create LineChart with extra axis padding to avoid edge labels
                chart = ft.LineChart(
                    data_series=data_series,
                    border=ft.border.all(2, ft.Colors.with_opacity(0.3, ft.Colors.ON_SURFACE)),
                    horizontal_grid_lines=ft.ChartGridLines(
                        interval=ystep,
                        color=ft.Colors.with_opacity(0.2, ft.Colors.ON_SURFACE),
                        width=1
                    ),
                    vertical_grid_lines=ft.ChartGridLines(
                        interval=xstep,
                        color=ft.Colors.with_opacity(0.2, ft.Colors.ON_SURFACE),
                        width=1
                    ),
                    tooltip_bgcolor=ft.Colors.with_opacity(0.8, ft.Colors.BLUE_GREY),
                    min_y=y_min - ystep,
                    max_y=y_max + ystep,
                    min_x=x_min - xstep,
                    max_x=x_max + xstep,
                    expand=True,
                    bottom_axis=bottom_axis,
                    left_axis=left_axis,
                    on_chart_event=self._on_chart_event,
                )
                
                # Keep references for hover lookup
                self._chart_x = x_data
                self._chart_ys = [df.iloc[:, i + 1].values for i in range(len(y_columns))]
                self._x_range = (x_min - axis_padding_x, x_max + axis_padding_x)
                self._y_range = (y_min - axis_padding_y, y_max + axis_padding_y)
                
                # Replace placeholder with live chart
                self.plot_stack.controls[0] = chart
                self.plot_stack.update()
                
            except ImportError:
                print("Pandas is not installed. Please install it to use this feature.")
                
        except Exception as e:
            traceback.print_exc()
            self.plot_stack.controls[0].content = ft.Text(
                f"Error loading plot: {str(e)}",
                color=ft.Colors.ON_SURFACE
            )
            self.plot_stack.update()

    def _make_axis_ticks(self, start, stop, count=None):
        """Generate axis ticks with automatic SI-prefix scaling."""

        if start == stop:
            return [start]

        prefixes = {
            -12: "p", -9: "n", -6: "u", -3: "m",
            0: "", 3: "k", 6: "M", 9: "G"
        }

        rng = abs(stop - start)
        # Find nearest power of 10 multiple of 3
        exp3 = int(math.floor(math.log10(rng) / 3) * 3)

        # Clamp to available prefixes
        exp3 = max(min(exp3, 9), -12)

        scale = 10 ** -exp3
        prefix = prefixes[exp3]

        scaled_start = start * scale
        scaled_stop = stop * scale

        if count is None:
            step = (scaled_stop - scaled_start) / 5
        else:
            step = (scaled_stop - scaled_start) / count

        # Round step to a "nice" number (1, 2, 5 × 10^n)
        exp = math.floor(math.log10(step))
        frac = step / (10 ** exp)
        if frac < 1.5:
            nice_frac = 1
        elif frac < 3.5:
            nice_frac = 2
        elif frac < 7.5:
            nice_frac = 5
        else:
            nice_frac = 10
        nice_step = nice_frac * 10 ** exp

        # Generate ticks
        first = math.floor(scaled_start / nice_step) * nice_step
        last = math.ceil(scaled_stop / nice_step) * nice_step
        ticks_scaled = []
        val = first
        while val <= last + 1e-12:
            ticks_scaled.append(val)
            val += nice_step

        # Scale back to original units
        ticks = [t / scale for t in ticks_scaled]

        print(ticks_scaled, prefix, scale, nice_step)

        return ticks_scaled, 1/scale, nice_step

    def _on_chart_event(self, e):
        """Update the live-value labels while the mouse moves over the chart"""
        # Ensure we have chart data stored
        if not hasattr(self, '_chart_x') or not hasattr(self, '_chart_ys'):
            return
        
        # The chart event provides the index of the hovered point in e.spots["spot_index"]
        try:
            spot_index = e.spots[0]["spot_index"]
        except (TypeError, KeyError, IndexError):
            # Fallback: if no spot index, do nothing
            return
        
        # Guard against out‑of‑range indices
        if spot_index < 0 or spot_index >= len(self._chart_x):
            return
        
        # Retrieve the X value and the first Y series value for the hovered point
        x_val = self._chart_x[spot_index]
        y_vals = [ys[spot_index] for ys in self._chart_ys if spot_index < len(ys)]
        y_val = y_vals[0] if y_vals else None
        
        # Clamp values to the axis ranges (optional but keeps labels tidy)
        x_min, x_max = self._x_range
        y_min, y_max = self._y_range
    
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
    
    def clear(self):
        """Clear the image and plot displays"""
        self.image_control.content = ft.Text("No image loaded", color=ft.Colors.ON_SURFACE)
        self.plot_stack.controls[0] = ft.Container(
            content=ft.Text("No simulation data available", color=ft.Colors.ON_SURFACE),
            alignment=ft.alignment.center,
            expand=True,
        )
        self.view_toggle.value = False
        self.image_control.visible = True
        self.plotly_control.visible = False
        self.update()
    
    def show_info_dialog(self, e):
        """Show a dialog with information about the current simulation data"""
        import os
        import pandas as pd
        
        info_content = []
        
        # Circuit file location - use run_info if available, otherwise fallback
        try:
            if hasattr(self, 'last_run_info') and self.last_run_info and 'filename' in self.last_run_info:
                circuit_path = self.last_run_info['filename']
                if os.path.exists(circuit_path):
                    info_content.append(ft.Text(f"Circuit file: {circuit_path}", size=14))
                else:
                    info_content.append(ft.Text(f"Circuit file: {circuit_path} (not found)", size=14))
            else:
                # Fallback to tmp directory
                working_dir = os.path.join(os.getcwd(), "tmp")
                circuit_path = os.path.join(working_dir, "circuit.cir")
                
                if os.path.exists(circuit_path):
                    info_content.append(ft.Text(f"Circuit file: {circuit_path}", size=14))
                else:
                    # Fallback to current tab if tmp file doesn't exist
                    if self.main_app and hasattr(self.main_app, 'editor_area'):
                        current_tab = self.main_app.editor_area.tabs.tabs[self.main_app.editor_area.tabs.selected_index]
                        if hasattr(current_tab, 'file_path') and current_tab.file_path:
                            info_content.append(ft.Text(f"Circuit file: {current_tab.file_path}", size=14))
                        else:
                            info_content.append(ft.Text("Circuit file: Not saved", size=14))
                    else:
                        info_content.append(ft.Text("Circuit file: Unknown", size=14))
        except Exception as ex:
            info_content.append(ft.Text(f"Circuit file: Unknown ({str(ex)})", size=14))
        
        # Add separator
        info_content.append(ft.Divider())
        
        # Try to load simulation data
        try:
            working_dir = os.path.join(os.getcwd(), "tmp")
            csv_path = os.path.join(working_dir, "simulation_results.csv")
            
            if os.path.exists(csv_path):
                df = pd.read_csv(csv_path, delim_whitespace=True, header=None)
                df = df.apply(pd.to_numeric, errors='coerce').dropna()
                
                if len(df.columns) >= 2:
                    x_data = df.iloc[:, 0].values
                    y_data = df.iloc[:, 1:].values.flatten()
                    
                    info_content.append(ft.Text(f"Data points: {len(x_data)}", size=14))
                    info_content.append(ft.Text(f"X range: {x_data.min():.3g} to {x_data.max():.3g}", size=14))
                    info_content.append(ft.Text(f"Y range: {y_data.min():.3g} to {y_data.max():.3g}", size=14))
                    
                    # Show additional series info
                    if len(df.columns) > 2:
                        info_content.append(ft.Text(f"Number of series: {len(df.columns) - 1}", size=14))
                        
                    # Show file info
                    file_size = os.path.getsize(csv_path) / 1024  # KB
                    info_content.append(ft.Text(f"Data file size: {file_size:.1f} KB", size=14))
                    
                else:
                    info_content.append(ft.Text("No valid data for plotting", size=14))
            else:
                info_content.append(ft.Text("No simulation data found", size=14))
                
        except Exception as e:
            info_content.append(ft.Text(f"Error loading data: {str(e)}", size=14))
        
        # Create and show dialog
        info_dialog = ft.AlertDialog(
            title=ft.Text("Simulation Information"),
            content=ft.Container(
                content=ft.Column(info_content, spacing=10, tight=True),
                padding=10
            ),
            actions=[
                ft.TextButton("Close", on_click=lambda e: self._close_info_dialog(info_dialog))
            ]
        )
        
        self.page.dialog = info_dialog
        info_dialog.open = True
        self.page.open(info_dialog)
    
    def _close_info_dialog(self, dialog):
        """Close the info dialog"""
        dialog.open = False
        self.page.update()
    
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
