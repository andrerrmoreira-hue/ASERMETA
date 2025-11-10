
# --------------------------
#     INCLUDES
# --------------------------

import math
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, Circle as MplCircle



# --------------------------
#      PUBLIC METHODS
# --------------------------

def showCurvesLaser(filename="litho_commands.txt", beamDiameter=1):
    """Simulates lithography path with constant geometric thickness for the laser beam."""
    x_positions = []
    y_positions = []
    z_positions = []
    laser_states = []
    current_pos = (None, None, None)  # (x, y, z)
    laser_on = False
    
    with open(filename, "r") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            # Handle laser commands
            if line == "LASER_ON":
                laser_on = True
                continue
            elif line == "LASER_OFF":
                laser_on = False
                continue

            # Process movement commands
            try:
                parts = line.split(',')
                x = float(parts[0])
                y = float(parts[1])
                z = float(parts[2])
                
                if current_pos != (None, None, None):
                    x_positions.append((current_pos[0], x))
                    y_positions.append((current_pos[1], y))
                    z_positions.append((current_pos[2], z))
                    laser_states.append(laser_on)
                
                current_pos = (x, y, z)
            except (ValueError, IndexError):
                print(f"Skipping invalid line: {line}")
                continue

    # Create plot with proper axis limits (adjust as needed)
    plt.figure(figsize=(10, 6))
    ax = plt.gca()
    ax.set_title("Motor Path with Circular Laser Caps")
    ax.set_xlabel("X Position (µm)")
    ax.set_ylabel("Y Position (µm)")
    ax.grid(True, alpha=0.3)
    
    # Loop through each segment using an index.
    for i in range(len(x_positions)):
        x1, x2 = x_positions[i]
        y1, y2 = y_positions[i]
        z1, z2 = z_positions[i]  # Use the end point's z-value for thickness.
        laser = laser_states[i]
        
        # Calculate the beam diameter (thickness) at the segment's z.
        #thickness = calculate_beam_diameter(z2, RADIUS_FOCAL_POINT, HEIGHT_FOCAL_POINT)
        thickness = beamDiameter

        
        # Create the thick segment polygon.
        poly_coords = _thick_line_segment(x1, y1, x2, y2, thickness)
        color = 'red' if laser else 'gray'
        patch = MplPolygon(poly_coords, closed=True, facecolor=color, edgecolor=color, alpha=0.7)
        ax.add_patch(patch)
        
        # Add a circular cap at the endpoint (x2, y2).
        # The cap radius is half of the thickness.
        cap = MplCircle((x2, y2), radius=thickness/2, facecolor=color, edgecolor=color, alpha=0.7)
        ax.add_patch(cap)
    
    # Adjust axis limits to show all patches.
    ax.relim()
    ax.autoscale_view()
    ax.set_aspect('equal', adjustable='box')
    plt.show()



# ---------------------------------------------------------------------------
#                           PRIVATE METHODS
# ----------------------------------------------------------------------------

def _thick_line_segment(x1, y1, x2, y2, thickness):
    """(x2, y2), with the specified thickness (in data units).
    
    Returns:
        A list of four (x, y) tuples (polygon vertices).
    """
    dx = x2 - x1
    dy = y2 - y1
    seg_length = math.hypot(dx, dy)
    #Compute the four vertices of a rectangle that represents a thick line segment
    #between (x1, y1) and dx, dy)
    if seg_length == 0:
        # If the points are identical, return a square of side 'thickness'
        return [(x1 - thickness/2, y1 - thickness/2), 
                (x1 + thickness/2, y1 - thickness/2), 
                (x1 + thickness/2, y1 + thickness/2), 
                (x1 - thickness/2, y1 + thickness/2)]
    
    # Compute the perpendicular (normal) vector, and normalize it:
    nx = -dy / seg_length
    ny = dx / seg_length
    
    # Half thickness (offset in both directions)
    offset = thickness / 2.0
    ox = nx * offset
    oy = ny * offset
    
    # Four vertices of the thick line polygon
    # Starting point offset in one direction, ending point offset in same direction,
    # then ending point offset in the opposite direction, and finally the starting point offset oppositely.
    A = (x1 + ox, y1 + oy)
    B = (x1 - ox, y1 - oy)
    C = (x2 - ox, y2 - oy)
    D = (x2 + ox, y2 + oy)
    return [A, B, C, D]