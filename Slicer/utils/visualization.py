"""
Visualization Utilities for Polygon Processing

Provides debug and visualization tools for working with polygon data. Maintains
consistent formatting across the project while keeping all visualization logic
in one place.
"""

# --------------------------
#     imports
# --------------------------

import matplotlib.pyplot as plt
#from random import random
import random
import numpy as np
from shapely.geometry import Polygon




# --------------------------
# Polygon Visualization
# --------------------------

def plotPolygons(polygons):
    """Visualize extracted polygons with automatic coloring and labeling.
    
    Preserves original functionality exactly while adding type hints and docs.
    
    Args:
        polygons: List of polygons where each polygon is a list of (x,y) points
    """
    plt.figure(figsize=(10, 6))
    
    for idx, poly in enumerate(polygons):

        if not poly:
            continue

        # Close the polygon if not already closed
        if poly[0] != poly[-1]:
            poly = poly + [poly[0]]
            
        x, y = zip(*poly)
        color = (random.random(), random.random(), random.random())
        plt.plot(x, y, color=color, linewidth=1.5)

        #plt.text(x[0], y[0], str(idx+1), fontsize=8, ha='center', va='center')

    plt.gca().set_aspect('equal')
    plt.title(f"Polygons: {len(polygons)}")
    plt.grid(True, alpha=0.2)
    plt.tight_layout()
    plt.show()




def printPoints(points):
        """Print the points of all polygons
    
        Args:
            points: List of points
        """
        print("Polygon points:")
        for pt in points:
            print(f"({pt[0]:.4f}, {pt[1]:.4f})")
        print("-" * 30)  # separator line




def plotLaserPathByGroups(polyGroups, offsetGroups):
    """
    Plots original polygons vs their offset laser paths with color coding
    
    Parameters:
        polyGroups (list): List of original polygon groups
            Format: [ [poly1, poly2,...], [poly3,...], ... ] 
            Where each poly is [(x1,y1), (x2,y2),...]
            
        offsetGroups (list): Corresponding offset path groups
            Same structure as polyGroups
            
    Visualization:
        - Blue solid lines: Original polygons  
        - Red dashed lines: Offset laser paths
        - Automatic equal axis scaling
        - Grid overlay for measurement reference
    """
    plt.figure(figsize=(8, 8))

    for orig_group, off_group in zip(polyGroups, offsetGroups):
        for orig_poly, off_poly in zip(orig_group, off_group):
            orig = np.array(orig_poly)
            off = np.array(off_poly)

            plt.plot(orig[:, 0], orig[:, 1], 'bo-', linewidth=2)
            plt.plot(off[:, 0], off[:, 1], 'ro--', linewidth=2)

    plt.xlabel('X')
    plt.ylabel('Y')
    plt.title('Original (blue) vs Offset (red)')
    plt.axis('equal')
    plt.grid(True)
    plt.show()





def printPolyTypeShaply(polygon):
    """
    Visualizes Shapely Polygon objects with hole detection
    
    Args:
        polygon: Either a Shapely Polygon or list of points
            - For Shapely Polygons: 
              * Blue outline for exterior ring
              * Red outlines for interior holes
            - For point lists: Green dashed line
    """
    
    fig, ax = plt.subplots()

    if isinstance(polygon, Polygon):  # Check if it's a real Polygon (sometimes it's just list of points)
        x, y = polygon.exterior.xy
        ax.plot(x, y, color='blue')

        for interior in polygon.interiors:
            xh, yh = interior.xy
            ax.plot(xh, yh, color='red')  # plot holes in red
    else:
        # If it's just a list of points, plot them as a simple line
        x, y = zip(*polygon)
        ax.plot(x, y, color='green')  # dashed green line for simple polylines

    ax.set_aspect('equal')
    plt.title("All Processed Polygons")
    plt.show()




def plotPolyOffsetVsOriginal(original_poly, offset_poly):
    """
    Visualizes the relationship between an original polygon and its offset version
    
    Args:
        original_poly (shapely.Polygon): The input polygon geometry
        offset_poly (shapely.Polygon): The shrunk/expanded version of the polygon
        
    Visual Features:
        - Blue solid line: Original polygon boundary
        - Red dashed line: Offset polygon boundary
    """      
     
    plt.figure(figsize=(6, 6))

    orig_coords = list(original_poly.exterior.coords)
    orig_np = np.array(orig_coords)
    off_coords = list(offset_poly.exterior.coords)
    off_np = np.array(off_coords)

    plt.plot(orig_np[:, 0], orig_np[:, 1], 'b-o', label='Original', linewidth=1)
    plt.plot(off_np[:, 0], off_np[:, 1], 'r--', label='Offset', linewidth=2)
    plt.axis('equal')
    plt.grid(True)
    plt.legend()
    plt.title('Original vs Offset Polygon')
    plt.show()




def plotSingleLine(original_poly, offset_points, centerline_points):
    """
    Visualizes the centerline generation process for a polygon
    
    Args:
        original_poly (shapely.Polygon): The input polygon geometry
        offset_points (list): Points along the offset polygon boundary 
            [(x1,y1), (x2,y2),...]
        centerline_points (list): Computed centerline points 
            [(x1,y1), (x2,y2),...]
            
    Visual Elements:
        - Blue solid: Original polygon boundary (filled with 10% opacity)
        - Red dashed: Offset polygon boundary with points
        - Magenta solid: Final centerline with points
    """
    
    plt.figure(figsize=(10, 10))
    
    # Plot original polygon (blue)
    x_orig, y_orig = original_poly.exterior.xy
    plt.plot(x_orig, y_orig, 'b-', linewidth=2, label='Original Polygon')
    plt.fill(x_orig, y_orig, 'b', alpha=0.1)
    
    # Plot offset outline (red)
    x_offset, y_offset = zip(*offset_points)
    plt.plot(x_offset, y_offset, 'r-', linewidth=1.5, label='Offset Outline')
    plt.plot(x_offset, y_offset, 'ro', markersize=3, alpha=0.5)
    
            # Plot offset outline (red)
    x_offset, y_offset = zip(*centerline_points)
    plt.plot(x_offset, y_offset, 'm-', linewidth=1.5, label='Single line')
    plt.plot(x_offset, y_offset, 'mo', markersize=3, alpha=0.5)

    # Plot settings
    plt.title(f"Polygon Comparison\nOriginal ({len(x_orig)} pts) vs Offset ({len(offset_points)} pts) vs single line ({len(centerline_points)})")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.gca().set_aspect('equal')
    
    plt.show()





def  plotLaserFilledPoly(original_poly, filled_paths):
    """
    Visualizes the original polygon and its filled offset paths for laser processing.
    
    Args:
        original_poly (shapely.Polygon): The original polygon geometry
        filled_paths (list): List of offset paths generated by fillPolygon()
            Each path is a list of (x,y) coordinate tuples
            
    Displays:
        - Original polygon in blue solid line
        - Offset paths in red dashed lines
        - Properly scaled equal-aspect plot with legend and grid
    """

    plt.figure(figsize=(6, 6))

    # Plot the original polygon correctly
    original_coords = list(original_poly.exterior.coords)
    original_np = np.array(original_coords)
    plt.plot(original_np[:, 0], original_np[:, 1], 'b-', label='Original', linewidth=1)

    for i, polyline in enumerate(filled_paths):
        if not polyline:
            continue
        offset_np = np.array(polyline)
        if offset_np.ndim != 2 or offset_np.shape[1] != 2:
            continue
        plt.plot(offset_np[:, 0], offset_np[:, 1], 'r--', alpha=0.6, label='Offset' if i == 0 else "")

    plt.axis('equal')
    plt.grid(True)
    plt.legend()
    plt.title('Filled Polygon with Offsets')
    plt.show()




def printOffsetPoints(filled_paths):
    """
    Prints detailed information about polygon paths in a structured format.
    
    Args:
        filled_paths (list): List of polygon paths where each path is 
                           a list of (x,y) coordinate tuples
        title (str): Optional header title for the output
    
    Outputs:
        - Prints each path with point-by-point details including:
          * Polygon index
          * Number of points
          * Each coordinate with start/end markers
    """
    
    print("\n--- All Offset Polygon Points ---")
    for i, polyline in enumerate(filled_paths):
        if not polyline:
            continue
        print(f"\nPolygon {i}: {len(polyline)} points")
        for idx, pt in enumerate(polyline):
            marker = ""
            if idx == 0:
                marker = "<-- start"
            elif idx == len(polyline) - 1:
                if pt == polyline[0]:
                    marker = "<-- end (same as start)"
                else:
                    marker = "<-- end"
            print(f"  {idx:>3}: {pt} {marker}")



def plotPolyAfterRemovePoints(poly, points, finalLenght, minDist):
        plt.figure(figsize=(10, 5))
        
        # Convert to numpy arrays for plotting
        filtered = np.array(poly)
        
        plt.plot(filtered[:,0], filtered[:,1], 'r-o', markersize=3, linewidth=1.5, label='Filtered')
        
        plt.title(f'Point Removal: {len(points)} → {finalLenght} points\n(min_dist = {minDist} μm)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.gca().set_aspect('equal')
        plt.show()




def plotPolyGroups(groups):
    """
    Visualizes grouped polygons with unique colors for each group.

    Args:
        groups: List of polygon groups, each containing lists of (x, y) points

    Returns:
        None
    """
    colors = ["#"+''.join(random.choices('0123456789ABCDEF', k=6)) for _ in range(len(groups))]
    for g_idx, group in enumerate(groups):
        for poly in group:
            x, y = zip(*poly)
            plt.plot(x + (x[0],), y + (y[0],), color=colors[g_idx])
    plt.gca().set_aspect('equal', adjustable='box')
    plt.title("Grouped Polygons")
    plt.show()





def printPolyGroups(groups):
    """
    Prints the group of polygon and polygon indices with coordinates.

    Args:
        groups: List of polygon groups, each containing lists of (x, y) points

    Returns:
        None
    """
    for g_idx, group in enumerate(groups):
        print(f"\nGroup {g_idx + 1}:")
        for p_idx, poly in enumerate(group):
            print(f"  Polygon {p_idx + 1}:")
            for point in poly:
                print(f"    {point}")





def plotPolyGroupsOptimized(groups):
        polyCounter = 1
        plt.figure()
        for group_index, group in enumerate(groups):
            for idx, poly in enumerate(group):
                color = (random.random(), random.random(), random.random())
                xs = [p[0] for p in poly] + [poly[0][0]]
                ys = [p[1] for p in poly] + [poly[0][1]]
                plt.plot(xs, ys, color=color)
                plt.plot(poly[0][0], poly[0][1], 'ro') 
                plt.text(poly[0][0], poly[0][1], str(polyCounter), fontsize=10, color=color)
                polyCounter += 1

        plt.title(f"Group {group_index + 1} Optimized")
        plt.axis("equal")
        plt.show()