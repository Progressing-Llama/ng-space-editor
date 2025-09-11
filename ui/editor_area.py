import flet as ft


class EditorArea(ft.Container):
    def __init__(self, on_file_status_change=None):
        super().__init__()
        self.expand = True
        self.on_file_status_change = on_file_status_change
        
        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[],
            expand=True,
        )
        
        self.welcome_message = ft.Container(
            content=ft.Column([
                ft.Text("No files open", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Create a new file or open an existing one to get started", size=16),
            ], alignment=ft.MainAxisAlignment.CENTER),
            alignment=ft.alignment.center,
            expand=True,
            visible=True
        )
        
        self.content_area = ft.Stack([
            self.welcome_message,
            self.tabs
        ], expand=True)
        
        self.content = self.content_area
    
    def did_mount(self):
        """Called when control is added to the page"""
        super().did_mount()
    
    def add_new_tab(self, filename, content="", file_path=None):
        """Add a new tab with the given filename and content"""
        text_field = ft.TextField(
            value=content,
            multiline=True,
            expand=True,
            border_color=ft.Colors.TRANSPARENT,
            content_padding=10,
        )
        
        # Add predictive text functionality
        text_field.on_change = lambda e: self._on_text_change(e, text_field)
        
        new_tab = ft.Tab(
            text=filename,
            content=text_field
        )
        new_tab.file_path = file_path  # Store file path for session restore
        
        # Create prediction dropdown (initially hidden)
        prediction_dropdown = ft.Dropdown(
            options=[],
            width=150,
            visible=False,
            dense=True,
        )
        
        # Stack for text field and dropdown
        tab_content = ft.Stack(
            controls=[
                text_field,
                ft.Container(
                    content=ft.Container(
                        content=prediction_dropdown,
                        height=200,
                        bgcolor=ft.Colors.SURFACE,
                        border=ft.border.all(1, ft.Colors.OUTLINE),
                        border_radius=5,
                    ),
                    right=10,
                    top=40,
                    visible=False,
                )
            ],
            expand=True
        )
        
        new_tab.content = tab_content
        new_tab.text_field = text_field
        new_tab.prediction_dropdown = prediction_dropdown
        
        # Store references for prediction functionality
        text_field._prediction_container = tab_content.controls[1]
        
        self.tabs.tabs.append(new_tab)
        self.tabs.selected_index = len(self.tabs.tabs) - 1
        self.welcome_message.visible = False
        self.tabs.visible = True
        if self.page:  # Only update if control is already mounted
            self.update()
        if self.on_file_status_change:
            self.on_file_status_change(bool(self.tabs.tabs))
    
    def open_file(self, filepath, filename):
        """Open a file in a new tab"""
        try:
            with open(filepath, 'r') as f:
                content = f.read()
            self.add_new_tab(filename, content, file_path=filepath)
        except Exception as e:
            print(f"Error opening file: {e}")
    
    def save_current_tab(self, filepath):
        """Save the current tab's content to file"""
        if self.tabs.tabs:
            active_tab = self.tabs.tabs[self.tabs.selected_index]
            text_field = active_tab.content
            if hasattr(text_field, 'value'):
                try:
                    with open(filepath, 'w') as f:
                        f.write(text_field.value)
                    return True
                except Exception as e:
                    print(f"Error saving file: {e}")
                    return False
        return False
    
    def get_current_tab_text(self):
        """Get text from current tab"""
        if self.tabs.tabs:
            active_tab = self.tabs.tabs[self.tabs.selected_index]
            text_field = active_tab.content
            return text_field.value if hasattr(text_field, 'value') else ""
        return ""
    
    def close_current_tab(self):
        """Close the currently active tab"""
        if self.tabs.tabs:
            current_index = self.tabs.selected_index
            self.tabs.tabs.pop(current_index)
            
            if self.tabs.tabs:
                # Select the previous tab or first tab
                new_index = max(0, current_index - 1)
                self.tabs.selected_index = new_index
            else:
                # No tabs left, show welcome message
                self.welcome_message.visible = True
                self.tabs.visible = False
            
            if self.page:
                self.update()
            if self.on_file_status_change:
                self.on_file_status_change(bool(self.tabs.tabs))
    
    def save_current_tab(self):
        """Save the current tab's content"""
        if not self.tabs.tabs:
            return None
            
        active_tab = self.tabs.tabs[self.tabs.selected_index]
        text_field = active_tab.text_field
        
        if hasattr(text_field, 'value'):
            return text_field.value
        return None

    def _on_text_change(self, e, text_field):
        """Handle text changes for predictive text"""
        if not hasattr(text_field, '_prediction_container'):
            return
            
        text = text_field.value
        cursor_pos = text_field.cursor_position
        
        # Check for "V(" pattern
        if cursor_pos >= 2 and text[cursor_pos-2:cursor_pos] == "V(":
            # Extract nodes from the current netlist
            nodes = self._extract_nodes(text)
            
            # Show prediction dropdown
            dropdown = text_field._prediction_container.content.content
            container = text_field._prediction_container
            
            dropdown.options = [ft.dropdown.Option(node) for node in nodes[:10]]  # Limit to 10 suggestions
            container.visible = bool(nodes)
            container.update()
            
            # Auto-close bracket and position cursor
            new_text = text[:cursor_pos] + ")" + text[cursor_pos:]
            text_field.value = new_text
            text_field.cursor_position = cursor_pos
            text_field.update()
            
            # Handle dropdown selection
            def on_select(e):
                if e.control.value:
                    # Replace "V()" with selected node
                    before_bracket = text[:cursor_pos-1]
                    after_bracket = text[cursor_pos:]
                    new_text = before_bracket + e.control.value + ")" + after_bracket
                    text_field.value = new_text
                    text_field.cursor_position = len(before_bracket + e.control.value + ")")
                    text_field.update()
                    
                container.visible = False
                container.update()
                
            dropdown.on_change = on_select
            
        else:
            # Hide dropdown when not in prediction context
            if hasattr(text_field, '_prediction_container'):
                text_field._prediction_container.visible = False
                text_field._prediction_container.update()

    def _extract_nodes(self, text):
        """Extract node names from the netlist content"""
        nodes = set()
        
        # Parse each line for node references
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if line and not line.startswith('*') and not line.startswith('.'):
                # Split by whitespace
                parts = line.split()
                if len(parts) >= 3:
                    # Skip the component name and get the nodes
                    for part in parts[1:]:
                        if part.isdigit() or (part.startswith('V') and part[1:].isdigit()):
                            nodes.add(part)
        
        # Add common node names
        nodes.update(['0', 'GND', 'gnd', 'ground'])
        
        return sorted(list(nodes))
