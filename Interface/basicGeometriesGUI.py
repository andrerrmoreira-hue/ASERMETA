import json
import os
from pathlib import Path
from typing import Dict, Any

import customtkinter as ctk
from communication import Communication

class BasicGeometriesGUI:
    def __init__(self, parent_frame, comms: Communication):
        self.parent_frame = parent_frame
        self.comms = comms
        self.config_file = Path("config") / "geometry_settings.json"
        
        # Create config directory if it doesn't exist
        self.config_file.parent.mkdir(exist_ok=True)
        
        # Initialize with default values or load from file
        self.geometry_params = self.load_geometry_params()
        
        self.create_program_frameV2()


    def load_geometry_params(self) -> Dict[str, Dict[str, Any]]:
        """Load geometry parameters from JSON file or return defaults"""
        defaults = {
            "rectangle": {
                "width": 10.0,
                "thickness": 5.0,
                "start_x": 0.0,
                "start_y": 0.0,
                "height": 1.0,
                "speed": 10.0
            },
            "line": {
                "start_x": 0.0,
                "start_y": 0.0,
                "end_x": 10.0,
                "end_y": 10.0,
                "start_z": 1.0,
                "end_z": 1.0,
                "speed": 10.0,
                "Lcurrent":20
            },
            "curve": {
                "start_x": 0.0,
                "start_y": 0.0,
                "end_x": 10.0,
                "end_y": 10.0,
                "start_z": 1.0,
                "end_z": 1.0,
                "speed": 10.0,
                "curvature": 0.5,
                "numberOfPoints": 20
            }
        }
        
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    loaded = json.load(f)
                    # Validate and convert all numeric values
                    for geom_type in loaded:
                        for param in loaded[geom_type]:
                            try:
                                loaded[geom_type][param] = float(loaded[geom_type][param])
                            except (ValueError, TypeError):
                                # If conversion fails, use default
                                loaded[geom_type][param] = defaults[geom_type].get(param, 0.0)
                    return loaded
        except (json.JSONDecodeError, ValueError, TypeError) as e:
            print(f"Error loading config: {e}. Using defaults.")
        
        return defaults


    def save_geometry_params(self, geom_type: str, params: Dict[str, Any]):
        """Save current parameters for a specific geometry type to JSON file"""
        try:
            # First load current config to preserve other geometry types
            current_config = self.load_geometry_params()
            # Update just our geometry type
            current_config[geom_type] = params
            
            with open(self.config_file, 'w') as f:
                json.dump(current_config, f, indent=4)
                
            # Update in-memory copy
            self.geometry_params[geom_type] = params
        except Exception as e:
            print(f"Error saving config: {e}")



    def create_program_frameV2(self):
        self.parent_frame.grid_propagate(False)

        title_label_program = ctk.CTkLabel(self.parent_frame, text="Program", font=("Arial", 15, "bold"))
        title_label_program.grid(row=0, column=0, pady=10, sticky="nsew")
        self.parent_frame.grid_columnconfigure(0, weight=1)  # Allow column 0 to expand, center the label

        self.drawRetangle = ctk.CTkButton(self.parent_frame, text="Draw Retangle", hover_color="#1E90FF", width=150, command=self.drawRetangleFrame)
        self.drawRetangle.grid(row=1, column=0, padx=(10,0), pady=(20,0), sticky="w")

        self.drawline = ctk.CTkButton(self.parent_frame, text="Draw Line", hover_color="#1E90FF", width=150, command=self.drawLineFrame)
        self.drawline.grid(row=2, column=0, padx=(10,0), pady=(20,0), sticky="w")

        self.curve = ctk.CTkButton(self.parent_frame, text="Draw Curve", hover_color="#1E90FF", width=150, command=self.drawCurveFrame)
        self.curve.grid(row=3, column=0, padx=(10,0), pady=(20,0), sticky="w")

        self.drawCircle = ctk.CTkButton(self.parent_frame, text="Draw Circle", hover_color="#1E90FF", width=150, command=self.drawLineFrame)
        self.drawCircle.grid(row=4, column=0, padx=(10,0), pady=(20,0), sticky="w")

        self.drawBarCode = ctk.CTkButton(self.parent_frame, text="Draw Barcode", hover_color="#1E90FF", width=150, command=self.drawLineFrame)
        self.drawBarCode.grid(row=5, column=0, padx=(10,0), pady=(20,0), sticky="w")

        self.runProgram = ctk.CTkButton(self.parent_frame, text="GO!", hover_color="#1E90FF", width=100, command=self.motorGoButtonV2)
        self.runProgram.grid(row=10, column=0, padx=(10,0), pady=(20,0), sticky="w")

        self.deleteCurves = ctk.CTkButton(self.parent_frame, text="Delete Curves", hover_color="#1E90FF", width=100, command=self.deleteCurvesButton)
        self.deleteCurves.grid(row=10, column=0, padx=(260,0), pady=(20,0), sticky="w")

        self.showCurves = ctk.CTkButton(self.parent_frame, text="Show Curves", hover_color="#1E90FF", width=100, command=self.showCurvesButton)
        self.showCurves.grid(row=10, column=0, padx=(140,0), pady=(20,0), sticky="w")

        self.submit_label = ctk.CTkLabel(self.parent_frame, text="Submit GDS file:", font=("Arial", 12))
        self.submit_label.grid(row=12, column=0, padx=(10,5), pady=(20,0), sticky="w")

        # File entry (rectangle) + Browse button
        self.gds_entry = ctk.CTkEntry(self.parent_frame, width=200, placeholder_text="Select .dxf file")
        self.gds_entry.grid(row=13, column=0, padx=(10,5), pady=(20,0), sticky="w")

        self.browse_button = ctk.CTkButton(self.parent_frame, text="Browse", width=80, command=self.browse_gds_file)
        self.browse_button.grid(row=13, column=0, padx=(220,0), pady=(20,0), sticky="w")

        # Slice button
        self.slice_button = ctk.CTkButton(self.parent_frame, text="Slice", hover_color="#1E90FF", width=100, command=self.slice_gds_file)
        self.slice_button.grid(row=15, column=0, padx=(10,10), pady=(10,0), sticky="w")


    def browse_gds_file(self):
        params = self.geometry_params["rectangle"]

    def slice_gds_file(self):
        params = self.geometry_params["rectangle"]  

    def drawRetangleFrame(self):
        dialog = ctk.CTkToplevel()
        dialog.title("Draw Rectangle")
        dialog.geometry("300x350")
        dialog.grab_set()
        dialog.geometry(f"+{1650//2 - 200}+{750//2 - 150}")

        # Widgets
        ctk.CTkLabel(dialog, text="Rectangle Parameters", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Frame for inputs
        input_frame = ctk.CTkFrame(dialog)
        input_frame.pack(pady=10, padx=20, fill="x")
        
        # Rectangle parameters
        params = self.geometry_params["rectangle"]
        fields = [
            ('width', "Width (mm):"),
            ('thickness', "Thickness (mm):"),
            ('start_x', "Start X (mm):"),
            ('start_y', "Start Y (mm):"),
            ('height', "Z height (mm):"),
            ('speed', "Speed (mm):")
        ]
        
        self.rect_entries = {}
        for row, (param, label_text) in enumerate(fields):
            ctk.CTkLabel(input_frame, text=label_text).grid(
                row=row, column=0, padx=5, pady=5, sticky="e"
            )
            entry = ctk.CTkEntry(input_frame, width=100)
            entry.insert(0, str(params.get(param, 0.0)))
            entry.grid(row=row, column=1, padx=5, pady=5)
            self.rect_entries[param] = entry

        # Button frame
        button_frame = ctk.CTkFrame(dialog)
        button_frame.pack(pady=10)
        
        ctk.CTkButton(
            button_frame, 
            text="Generate", 
            command=lambda: self.generate_rectangle(dialog)
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            button_frame, 
            text="Cancel", 
            command=dialog.destroy
        ).pack(side="left", padx=10)




    def generate_rectangle(self, dialog):
        try:
            # Get all current values
            params = {
                'width': float(self.rect_entries['width'].get()),
                'thickness': float(self.rect_entries['thickness'].get()),
                'start_x': float(self.rect_entries['start_x'].get()),
                'start_y': float(self.rect_entries['start_y'].get()),
                'height': float(self.rect_entries['height'].get()),
                'speed': float(self.rect_entries['speed'].get())
            }
            
            # Save to file
            self.save_geometry_params("rectangle", params)
            
            # Generate the rectangle
            self.comms.generateRetangle(
                start_x=params['start_x'],
                start_y=params['start_y'],
                width=params['width'],
                thickness=params['thickness'],
                Zheight=params['height'],
                speed=params['speed'],
                filename="litho_commands.txt"
            )
            
            dialog.destroy()
            
        except ValueError as e:
            print(f"Error: Invalid input - {e}")

    def cancelRetangle(self, dialog):
        dialog.destroy()



    def drawLineFrame(self):
        dialog = ctk.CTkToplevel()
        dialog.title("Draw Line")
        dialog.geometry("550x400")
        dialog.grab_set()  # Make it modal
        dialog.geometry(f"+{1650//2 - 200}+{750//2 - 150}")

        # Widgets
        ctk.CTkLabel(dialog, text="Line Parameters", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Frame for inputs - maintain your exact layout
        input_frame = ctk.CTkFrame(dialog)
        input_frame.pack(pady=10, padx=20, fill="x")
        
        # Load current line parameters
        line_params = self.geometry_params["line"]
        
        # Column headers
        ctk.CTkLabel(input_frame, text="X").grid(row=0, column=1, padx=80, pady=5, sticky="e")
        ctk.CTkLabel(input_frame, text="Y").grid(row=0, column=2, padx=50, pady=5, sticky="e")

        # Start Point - maintaining your exact positioning
        ctk.CTkLabel(input_frame, text="Start Point (mm):").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.line_startx_entry = ctk.CTkEntry(input_frame, width=100)
        self.line_startx_entry.insert(0, str(line_params['start_x']))
        self.line_startx_entry.grid(row=1, column=1, padx=5, pady=5)
        
        self.line_starty_entry = ctk.CTkEntry(input_frame, width=100)
        self.line_starty_entry.insert(0, str(line_params['start_y']))
        self.line_starty_entry.grid(row=1, column=2, padx=5, pady=5)

        # End Point
        ctk.CTkLabel(input_frame, text="End Point (mm):").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.line_endx_entry = ctk.CTkEntry(input_frame, width=100)
        self.line_endx_entry.insert(0, str(line_params['end_x']))
        self.line_endx_entry.grid(row=2, column=1, padx=5, pady=5)
        
        self.line_endy_entry = ctk.CTkEntry(input_frame, width=100)
        self.line_endy_entry.insert(0, str(line_params['end_y']))
        self.line_endy_entry.grid(row=2, column=2, padx=5, pady=5)

        # Z height labels
        ctk.CTkLabel(input_frame, text="Start").grid(row=3, column=1, padx=80, pady=5, sticky="e")
        ctk.CTkLabel(input_frame, text="End").grid(row=3, column=2, padx=50, pady=5, sticky="e")

        # Z height entries
        ctk.CTkLabel(input_frame, text="Z height (mm):").grid(row=4, column=0, padx=5, pady=(15,5), sticky="e")
        self.line_ZheightStart_entry = ctk.CTkEntry(input_frame, width=100)
        self.line_ZheightStart_entry.insert(0, str(line_params['start_z']))
        self.line_ZheightStart_entry.grid(row=4, column=1, padx=5, pady=5)
        
        self.line_ZheigthEnd_entry = ctk.CTkEntry(input_frame, width=100)
        self.line_ZheigthEnd_entry.insert(0, str(line_params['end_z']))
        self.line_ZheigthEnd_entry.grid(row=4, column=2, padx=5, pady=5)

        # speed
        ctk.CTkLabel(input_frame, text="Speed (mm):").grid(row=5, column=0, padx=5, pady=5, sticky="e")
        self.line_speed_entry = ctk.CTkEntry(input_frame, width=100)
        self.line_speed_entry.insert(0, str(line_params['speed']))
        self.line_speed_entry.grid(row=5, column=1, padx=5, pady=5)

        # speed
        ctk.CTkLabel(input_frame, text="Laser Current (mA):").grid(row=6, column=0, padx=5, pady=5, sticky="e")
        self.line_Lcurrent_entry = ctk.CTkEntry(input_frame, width=100)
        self.line_Lcurrent_entry.insert(0, str(line_params['Lcurrent']))
        self.line_Lcurrent_entry.grid(row=6, column=1, padx=50, pady=5)

        # Button frame - maintaining your layout
        button_frame = ctk.CTkFrame(dialog)
        button_frame.pack(pady=10)
        
        ctk.CTkButton(
            button_frame, 
            text="Generate", 
            command=lambda: self.generate_line(dialog)
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            button_frame, 
            text="Cancel", 
            command=dialog.destroy
        ).pack(side="left", padx=10)

    def generate_line(self, dialog):
        try:
            # Get all current values
            params = {
                'start_x': float(self.line_startx_entry.get()),
                'start_y': float(self.line_starty_entry.get()),
                'end_x': float(self.line_endx_entry.get()),
                'end_y': float(self.line_endy_entry.get()),
                'start_z': float(self.line_ZheightStart_entry.get()),
                'end_z': float(self.line_ZheigthEnd_entry.get()),
                'speed': float(self.line_speed_entry.get()),
                'Lcurrent':int(self.line_Lcurrent_entry.get())
            }
            
            # Save to file
            self.save_geometry_params("line", params)
            
            # Generate the line
            self.comms.generateLine(
                start_x=params['start_x'],
                start_y=params['start_y'],
                end_x=params['end_x'],
                end_y=params['end_y'],
                ZheightStart=params['start_z'],
                ZheightEnd=params['end_z'],
                speed=params['speed'],
                Lcurrent=params['Lcurrent'],
                filename="litho_commands.txt"
            )
            
            dialog.destroy()
            
        except ValueError as e:
            print(f"Error: Invalid input - {e}")
            # You could show an error message to the user here

    def cancelLine(self, dialog):
        dialog.destroy()
                




    def drawCurveFrame(self):
        dialog = ctk.CTkToplevel()
        dialog.title("Draw Curve")
        dialog.geometry("480x450")
        dialog.grab_set()  # Make it modal
        dialog.geometry(f"+{1650//2 - 200}+{750//2 - 150}")

        # Widgets
        ctk.CTkLabel(dialog, text="Curve Parameters", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Frame for inputs
        input_frame = ctk.CTkFrame(dialog)
        input_frame.pack(pady=10, padx=20, fill="x")
        
        # Load current curve parameters
        curve_params = self.geometry_params["curve"]
        
        # Column headers (maintaining your exact layout)
        ctk.CTkLabel(input_frame, text="X").grid(row=0, column=1, padx=80, pady=5, sticky="e")
        ctk.CTkLabel(input_frame, text="Y").grid(row=0, column=2, padx=50, pady=5, sticky="e")

        # Start Point
        ctk.CTkLabel(input_frame, text="Start Point (mm):").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.curve_startx_entry = ctk.CTkEntry(input_frame, width=100)
        self.curve_startx_entry.insert(0, str(curve_params['start_x']))
        self.curve_startx_entry.grid(row=1, column=1, padx=5, pady=5)
        
        self.curve_starty_entry = ctk.CTkEntry(input_frame, width=100)
        self.curve_starty_entry.insert(0, str(curve_params['start_y']))
        self.curve_starty_entry.grid(row=1, column=2, padx=5, pady=5)

        # End Point
        ctk.CTkLabel(input_frame, text="End Point (mm):").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.curve_endx_entry = ctk.CTkEntry(input_frame, width=100)
        self.curve_endx_entry.insert(0, str(curve_params['end_x']))
        self.curve_endx_entry.grid(row=2, column=1, padx=5, pady=5)
        
        self.curve_endy_entry = ctk.CTkEntry(input_frame, width=100)
        self.curve_endy_entry.insert(0, str(curve_params['end_y']))
        self.curve_endy_entry.grid(row=2, column=2, padx=5, pady=5)

        # Z height labels (maintaining your exact positioning)
        ctk.CTkLabel(input_frame, text="Start").grid(row=3, column=1, padx=80, pady=5, sticky="e")
        ctk.CTkLabel(input_frame, text="End").grid(row=3, column=2, padx=50, pady=5, sticky="e")

        # Z height entries
        ctk.CTkLabel(input_frame, text="Z height (mm):").grid(row=4, column=0, padx=5, pady=(15,5), sticky="e")
        self.curve_ZheightStart_entry = ctk.CTkEntry(input_frame, width=100)
        self.curve_ZheightStart_entry.insert(0, str(curve_params['start_z']))
        self.curve_ZheightStart_entry.grid(row=4, column=1, padx=5, pady=5)
        
        self.curve_ZheigthEnd_entry = ctk.CTkEntry(input_frame, width=100)
        self.curve_ZheigthEnd_entry.insert(0, str(curve_params['end_z']))
        self.curve_ZheigthEnd_entry.grid(row=4, column=2, padx=5, pady=5)

        # speed
        ctk.CTkLabel(input_frame, text="Speed (mm):").grid(row=5, column=0, padx=5, pady=5, sticky="e")
        self.curve_speed_entry = ctk.CTkEntry(input_frame, width=100)
        self.curve_speed_entry.insert(0, str(curve_params['speed']))
        self.curve_speed_entry.grid(row=5, column=1, padx=5, pady=5)

        # curvature
        ctk.CTkLabel(input_frame, text="Curvature (-1 to 1):").grid(row=6, column=0, padx=5, pady=5, sticky="e")
        self.curve_curvature_entry = ctk.CTkEntry(input_frame, width=100)
        self.curve_curvature_entry.insert(0, str(curve_params['curvature']))
        self.curve_curvature_entry.grid(row=6, column=1, padx=5, pady=5)

        # number of Points
        ctk.CTkLabel(input_frame, text="Number Of Points:").grid(row=7, column=0, padx=5, pady=5, sticky="e")
        self.curve_numPoints_entry = ctk.CTkEntry(input_frame, width=100)
        self.curve_numPoints_entry.insert(0, str(curve_params['numberOfPoints']))
        self.curve_numPoints_entry.grid(row=7, column=1, padx=5, pady=5)

        # Button frame (maintaining your layout)
        button_frame = ctk.CTkFrame(dialog)
        button_frame.pack(pady=10)
        
        ctk.CTkButton(
            button_frame, 
            text="Generate", 
            command=lambda: self.generateCurve(dialog)
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            button_frame, 
            text="Cancel", 
            command=dialog.destroy
        ).pack(side="left", padx=10)

    def generateCurve(self, dialog):
        try:
            # Get all current values
            params = {
                'start_x': float(self.curve_startx_entry.get()),
                'start_y': float(self.curve_starty_entry.get()),
                'end_x': float(self.curve_endx_entry.get()),
                'end_y': float(self.curve_endy_entry.get()),
                'start_z': float(self.curve_ZheightStart_entry.get()),
                'end_z': float(self.curve_ZheigthEnd_entry.get()),
                'speed': float(self.curve_speed_entry.get()),
                'curvature': float(self.curve_curvature_entry.get()),
                'numberOfPoints': int(self.curve_numPoints_entry.get())
            }
            
            # Validate curvature range
            if not -1 <= params['curvature'] <= 1:
                raise ValueError("Curvature must be between -1 and 1")
            
            # Save to file
            self.save_geometry_params("curve", params)
            
            # Generate the curve
            self.comms.generateCurve(
                start_x=params['start_x'],
                start_y=params['start_y'],
                end_x=params['end_x'],
                end_y=params['end_y'],
                ZheightStart=params['start_z'],
                ZheightEnd=params['end_z'],
                speed=params['speed'],
                numPoints=params['numberOfPoints'],
                curvature=params['curvature'],
                filename="litho_commands.txt"
            )
            
            dialog.destroy()
            
        except ValueError as e:
            print(f"Error: {e}")
            # You could show an error message to the user here

    def cancelCurve(self, dialog):
        dialog.destroy()




    def motorGoButtonV2(self):
        self.comms.motorGoButton()

    def deleteCurvesButton(self):
        self.comms.deleteCurves()
    
    def showCurvesButton(self):
        self.comms.showCurves(filename="litho_commands.txt")
