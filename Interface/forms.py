import numpy as np
import matplotlib.pyplot as plt
import os
from datetime import datetime

def generate_circle_points(cx, cy, radius, points=100, scale="um", filename="trajectory.txt"):
    """Generate circle coordinates and save to file"""
    with open("data.txt", "w"):
        pass

    theta = np.linspace(0, 2*np.pi, points)
    x = cx + radius * np.cos(theta)
    y = cy + radius * np.sin(theta)
    
    with open(filename, "w") as f:
        for xi, yi in zip(x, y):
            if scale == "cm":
                f.write(f"{xi:.6f},{yi:.6f}\n")
            elif scale == "mm":
                f.write(f"{xi:.4f},{yi:.4f}\n")      
            elif scale == "um":
                f.write(f"{xi:.2f},{yi:.2f}\n")          

    print(f"Generated {points} points → {filename}")
    return filename

#generate_circle_points(0, 0, 2, 100, scale="um", filename="trajectory.txt")

import numpy as np




def generate_curve(p1, p2, curvature=0.5, steps=100):
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    mid = ( (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 )
    
    length = np.hypot(dx, dy)
    if length == 0:
        return ["LASER_ON", (round(p1[0], 3), round(p1[1], 3)), "LASER_OFF"]
    
    perp_x = -dy / length
    perp_y = dx / length
    
    ctrl_offset = curvature * length
    ctrl = (mid[0] + perp_x * ctrl_offset, mid[1] + perp_y * ctrl_offset)
    
    t_values = np.linspace(0, 1, steps)
    curve = []
    
    # Add first point (positioning move, laser off)
    curve.append((round(p1[0], 3), round(p1[1], 3)))
    
    # Activate laser
    curve.append("LASER_ON")
    
    # Add remaining curve points (including start point again for continuity)
    for t in t_values:
        x = (1 - t)**2 * p1[0] + 2 * (1 - t) * t * ctrl[0] + t**2 * p2[0]
        y = (1 - t)**2 * p1[1] + 2 * (1 - t) * t * ctrl[1] + t**2 * p2[1]
        curve.append((round(x, 3), round(y, 3)))
    
    # Ensure exact end point
    curve[-1] = (round(p2[0], 3), round(p2[1], 3))
    
    # Deactivate laser
    curve.append("LASER_OFF")
    
    return curve





def save_all_curves(curves_dict, filename):
    with open(filename, 'w') as f:
        f.write("# Lithography Curves\n")
        for name, curve in curves_dict.items():
            f.write(f"# {name}\n")
            for item in curve:
                if isinstance(item, str):
                    f.write(f"{item}\n")
                else:
                    f.write(f"{item[0]:.3f},{item[1]:.3f}\n")
            f.write("\n")




def addCurve(p1, p2, curvature, num_points,units, filename="litho_commands.txt"):
    # Generate curve data
    curve_data = generate_curve(p1, p2, curvature, num_points)
    
    # Create unique curve identifier
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    curve_id = f"curve_{curvature}_{timestamp}"
    
    # Prepare file content
    content =  [f"# {curve_id}"]
    content += [f"# p1={p1}"]
    content += [f"# p2={p2}"]
    content += [f"# points={num_points}"]
    content += [f"# curvature={curvature}"]
    content += [f"# units={units}"]
    content += [item if isinstance(item, str) else f"{item[0]:.3f},{item[1]:.3f}" 
                for item in curve_data]
    
    # Append to file with proper formatting
    with open(filename, 'a') as f:
        if not os.path.exists(filename) or os.path.getsize(filename) == 0:
            f.write("# Lithography Project\n# Format: LASER_ON,points,LASER_OFF\n\n")
        f.write("\n".join(content))
        f.write("\n\n")  # Add spacing between curves




def deleteCurves(filename="litho_commands.txt"):
    """Clears all curves from file"""
    with open(filename, 'w') as f:
        f.write("# Lithography Project\n# Format: LASER_ON,points,LASER_OFF\n\n")





def simulate_lithography_execution(filename):
    """Simulates lithography path with proper comment handling"""
    x_positions = []
    y_positions = []
    laser_states = []
    current_x = None
    current_y = None
    laser_on = False  # Default laser state
    
    with open(filename, "r") as file:
        for line in file:
            line = line.strip()
            if not line:  # Skip empty lines
                continue
                
            # Skip comment lines and headers
            if line.startswith('#') or line.startswith('['):
                continue
                
            # Handle laser commands
            if line == "LASER_ON":
                laser_on = True
                continue
            elif line == "LASER_OFF":
                laser_on = False
                continue
                
            # Process coordinates
            try:
                x, y = map(float, line.split(','))
                
                # Simulate axis movement sequence
                if current_x is not None:
                    # X movement first
                    x_positions.extend([current_x, x])
                    y_positions.extend([current_y, current_y])
                    laser_states.extend([laser_on, laser_on])
                
                # Y movement second
                if current_y is not None:
                    x_positions.extend([x, x])
                    y_positions.extend([current_y, y])
                    laser_states.extend([laser_on, laser_on])
                
                current_x, current_y = x, y
                
            except ValueError:
                print(f"Skipping invalid line: {line}")
                continue
    
    # Create plot
    plt.figure(figsize=(10, 6))
    plt.title("Lithography Simulation (Actual Motor Movement Path)")
    plt.xlabel("X Position (µm)")
    plt.ylabel("Y Position (µm)")
    plt.grid(True, linestyle='--', alpha=0.5)
    
    # Plot laser-on segments in red, laser-off in gray
    prev_state = None
    start_idx = 0
    
    for i in range(1, len(laser_states)):
        if laser_states[i] != prev_state:
            if prev_state is not None:
                color = 'red' if prev_state else 'gray'
                plt.plot(x_positions[start_idx:i+1],
                         y_positions[start_idx:i+1],
                         color=color, linewidth=2)
            start_idx = i
            prev_state = laser_states[i]
    
    # Plot final segment
    color = 'red' if prev_state else 'gray'
    plt.plot(x_positions[start_idx:],
             y_positions[start_idx:],
             color=color, linewidth=2)
    
    plt.axis('equal')
    plt.show()





# Example usage for lithography control:
if __name__ == "__main__":
    # Test points (in micrometers or stage coordinates)
    START = (-8.000, -10.000)
    END = (-3.000, 10.000)
    
    # Generate curved path with different curvatures
    curves = {
        addCurve(p1=START, p2=END, curvature=0.3, num_points=200,  units="mm"),
        addCurve(p1=START, p2=END, curvature=0.7, num_points=200,  units="mm"),
        addCurve(p1=START, p2=END, curvature=-0.5, num_points=200, units="mm"),
    }
    #deleteCurves()

    #save_all_curves(curves, "litho_commands.txt")
    simulate_lithography_execution("litho_commands.txt")















# def plot_curve(points, color, label):
#     x, y = zip(*points)
#     plt.plot(x, y, color=color, label=label)

    # plt.figure(figsize=(8, 6))
    # for label, curve in curves.items():
    #     x, y = zip(*curve)
    #     plt.plot(x, y, label=label)
    
    # plt.scatter(*START, c='red', s=100, label='Start')
    # plt.scatter(*END, c='blue', s=100, label='End')
    # plt.xlabel("X Position (µm)")
    # plt.ylabel("Y Position (µm)")
    # plt.title("Corrected Lithography Paths")
    # plt.legend()
    # plt.grid(True)
    # plt.axis('equal')
    # plt.show()






















































# import customtkinter as ctk
# import numpy as np

# class DrawingApp(ctk.CTk):
#     def __init__(self):
#         super().__init__()
#         self.title("Drawing to Coordinates")
#         self.geometry("800x600")
        
#         # Canvas for drawing
#         self.canvas = ctk.CTkCanvas(self, bg="white", width=600, height=400)
#         self.canvas.pack(pady=20)
        
#         # Points storage
#         self.points = []
        
#         # Controls
#         self.clear_btn = ctk.CTkButton(self, text="Clear", command=self.clear_canvas)
#         self.clear_btn.pack(side=ctk.LEFT, padx=10)
        
#         self.export_btn = ctk.CTkButton(self, text="Export Points", command=self.export_points)
#         self.export_btn.pack(side=ctk.LEFT, padx=10)
        
#         # Event bindings
#         self.canvas.bind("<B1-Motion>", self.paint)

#     def paint(self, event):
#         x, y = event.x, event.y
#         self.points.append((x, y))  # Store coordinates
#         r = 3  # Dot radius
#         self.canvas.create_oval(x-r, y-r, x+r, y+r, fill="black")

#     def clear_canvas(self):
#         self.canvas.delete("all")
#         self.points = []

#     def export_points(self):
#         if not self.points:
#             print("No points to export!")
#             return
            
#         # Save points to file
#         with open("drawing_points.txt", "w") as f:
#             f.write("# X,Y coordinates from drawing\n")
#             for x, y in self.points:
#                 f.write(f"{x:.2f},{y:.2f}\n")

#         print(f"Exported {len(self.points)} points to drawing_points.txt")

# if __name__ == "__main__":
#     app = DrawingApp()