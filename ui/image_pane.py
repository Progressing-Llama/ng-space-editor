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
        
        # Live-value labels (placed below / left of chart)
        self.x_value_text = ft.Text("X: -", size=12, color=ft.Colors.ON_SURFACE)
        self.y_value_text = ft.Text("Y: -", size=12, color=ft.Colors.ON_SURFACE)
        
        # Containers to anchor the labels
        self.x_label_container = ft.Container(
            content=self.x_value_text,
            bottom=4,
            left=8,
            visible=False,
        )
        self.y_label_container = ft.Container(
            content=self.y_value_text,
            left=4,
            top=8,
            visible=False,
        )
        
        # Plot stack (chart + labels)
        self.plot_stack = ft.Stack([
            ft.Container(
                content=ft.Text("No simulation data available", color=ft.Colors.ON_SURFACE),
                alignment=ft.alignment.center,
                expand=True,
            ),
            self.x_label_container,
            self.y_label_container,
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
            working_dir = self.main_app.current_working_dir if self.main_app else os.getcwd()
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
                
                for i, col in enumerate(y_columns):
                    if i < len(df.columns) - 1:
                        y_data = df.iloc[:, i + 1].values
                        data_points = [
                            ft.LineChartDataPoint(float(x), float(y))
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
                x_ticks = self._make_axis_ticks(x_min - x_padding, x_max + x_padding, 5)
                bottom_axis = ft.ChartAxis(
                    labels=[ft.ChartAxisLabel(value=str(t)) for t in x_ticks],
                    show_labels=True,
                )
                
                # Build left axis (Y) – tick labels
                y_ticks = self._make_axis_ticks(y_min - y_padding, y_max + y_padding, 5)
                left_axis = ft.ChartAxis(
                    labels=[ft.ChartAxisLabel(value=str(t)) for t in y_ticks],
                    show_labels=True,
                )
                
                # Create LineChart with extra axis padding to avoid edge labels
                chart = ft.LineChart(
                    data_series=data_series,
                    border=ft.border.all(2, ft.Colors.with_opacity(0.3, ft.Colors.ON_SURFACE)),
                    horizontal_grid_lines=ft.ChartGridLines(
                        interval=1,
                        color=ft.Colors.with_opacity(0.2, ft.Colors.ON_SURFACE),
                        width=1
                    ),
                    vertical_grid_lines=ft.ChartGridLines(
                        interval=1,
                        color=ft.Colors.with_opacity(0.2, ft.Colors.ON_SURFACE),
                        width=1
                    ),
                    tooltip_bgcolor=ft.Colors.with_opacity(0.8, ft.Colors.BLUE_GREY),
                    min_y=y_min - axis_padding_y,
                    max_y=y_max + axis_padding_y,
                    min_x=x_min - axis_padding_x,
                    max_x=x_max + axis_padding_x,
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
                self.x_label_container.visible = True
                self.y_label_container.visible = True
                self.plot_stack.update()
                
            except ImportError:
                # Fallback for when pandas is not available
                with open(csv_path, 'r') as f:
                    lines = f.readlines()
                
                # Parse data manually
                data_points = []
                for line in lines:
                    parts = line.strip().split()
                    if len(parts) >= 2:
                        try:
                            x = float(parts[0])
                            y = float(parts[1])
                            data_points.append(ft.LineChartDataPoint(x, y))
                        except ValueError:
                            continue
                
                if data_points:
                    x_vals = [dp.x for dp in data_points]
                    y_vals = [dp.y for dp in data_points]
                    x_min = min(x_vals)
                    x_max = max(x_vals)
                    y_min = min(y_vals)
                    y_max = max(y_vals)
                    
                    data_series = [ft.LineChartData(
                        data_points=data_points,
                        stroke_width=3,
                        color=ft.Colors.CYAN,
                        curved=True,
                        stroke_cap_round=True,
                    )]
                    
                    # Calculate padding for axis
                    axis_padding_factor = 1.2
                    x_range = x_max - x_min
                    x_padding = max(x_range * 0.10, 0.1)
                    y_range = y_max - y_min
                    y_padding = max(y_range * 0.10, 0.1)
                    axis_padding_x = axis_padding_factor * x_padding
                    axis_padding_y = axis_padding_factor * y_padding
                    
                    # Build bottom axis (X) – tick labels using padded data range
                    x_ticks = self._make_axis_ticks(x_min - x_padding, x_max + x_padding, 5)
                    bottom_axis = ft.ChartAxis(
                        labels=[ft.ChartAxisLabel(value=str(t)) for t in x_ticks],
                        show_labels=True,
                    )
                    
                    # Build left axis (Y) – tick labels using padded data range
                    y_ticks = self._make_axis_ticks(y_min - y_padding, y_max + y_padding, 5)
                    left_axis = ft.ChartAxis(
                        labels=[ft.ChartAxisLabel(value=str(t)) for t in y_ticks],
                        show_labels=True,
                    )
                    
                    # Create LineChart with extended axis ranges to avoid edge labels
                    chart = ft.LineChart(
                        data_series=data_series,
                        border=ft.border.all(2, ft.Colors.with_opacity(0.3, ft.Colors.ON_SURFACE)),
                        horizontal_grid_lines=ft.ChartGridLines(
                            interval=1,
                            color=ft.Colors.with_opacity(0.2, ft.Colors.ON_SURFACE),
                            width=1
                        ),
                        vertical_grid_lines=ft.ChartGridLines(
                            interval=1,
                            color=ft.Colors.with_opacity(0.2, ft.Colors.ON_SURFACE),
                            width=1
                        ),
                        tooltip_bgcolor=ft.Colors.with_opacity(0.8, ft.Colors.BLUE_GREY),
                        min_y=y_min - axis_padding_y,
                        max_y=y_max + axis_padding_y,
                        min_x=x_min - axis_padding_x,
                        max_x=x_max + axis_padding_x,
                        expand=True,
                        bottom_axis=bottom_axis,
                        left_axis=left_axis,
                        on_chart_event=self._on_chart_event,
                    )
                    
                    # Keep references for hover lookup
                    self._chart_x = x_vals
                    self._chart_ys = [y_vals]
                    self._x_range = (x_min - axis_padding_x, x_max + axis_padding_x)
                    self._y_range = (y_min - axis_padding_y, y_max + axis_padding_y)
                    
                    # Replace placeholder with live chart
                    self.plot_stack.controls[0] = chart
                    self.x_label_container.visible = True
                    self.y_label_container.visible = True
                    self.plot_stack.update()
                else:
                    raise ValueError("No valid data found")
                
        except Exception as e:
            self.plot_stack.controls[0].content = ft.Text(
                f"Error loading plot: {str(e)}",
                color=ft.Colors.ON_SURFACE
            )
            self.plot_stack.update()
    
    def _make_axis_ticks(self, start, stop, count):
        """Generate nice round tick values for an axis"""
        import math
        if count <= 1:
            return [start, stop]
        step = (stop - start) / (count - 1)
        decade = 10 ** math.floor(math.log10(step)) if step != 0 else 1
        step = math.ceil(step / decade) * decade
        ticks = []
        current = start
        while current <= stop:
            ticks.append(current)
            current += step
        if not ticks:
            ticks = [start, stop]
        return ticks
    
    def _on_chart_event(self, e):
        """Update the live-value labels while the mouse moves over the chart"""
        # Ensure we have chart data stored
        if not hasattr(self, '_chart_x') or not hasattr(self, '_chart_ys'):
            return
        
        # The chart event provides the index of the hovered point in e.spots["spot_index"]
        try:
            spot_index = e.spots[0]["spot_index"]
        except (TypeError, KeyError):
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

        print(x_val, y_val)
        
        # Update live labels
        self.x_value_text.value = f"X: {x_val:.4g}"
        self.y_value_text.value = f"Y: {y_val:.4g}" if y_val is not None else "Y: -"
    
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
