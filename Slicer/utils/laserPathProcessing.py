    
################################################################
#             Methods contained in this file
################################################################

"""
removeClosePointsSingleLine(polys, min_dist, plot=False)
removeClosePoints(points, min_dist, printPoints=False, plot=False)
removeClosePointsAndMerge(polys, min_dist, printPoints=False)
reorderPolyPoints(polygon, direction='NORTHEAST')
smooth_and_densify(points, step=0.1)
densify_L_shapes(polygon, STEPFORSMOOTH)
"""

################################################################
#                          INCLUDES
################################################################

import numpy as np
import ctypes

from scipy import interpolate
from ctypes import c_float

from utils.polyAnalysis  import distance, is_axis_aligned, average_distance
from utils.visualization import plotPolyAfterRemovePoints


################################################################
# CALL FOR THE C FUNCTION (much daster then the python methods)
################################################################

class Point(ctypes.Structure):
    """CTypes structure for point data interchange with C library.
    Matches the C struct defined in polygon_types.h for memory compatibility.
    """
    _fields_ = [("x", ctypes.c_float),  # X coordinate (32-bit float)
                ("y", ctypes.c_float)]  # Y coordinate (32-bit float)

# Initialize C library interface
libSlice = ctypes.CDLL('bin/libSlice')

# Configure function prototypes for C library calls
libSlice.sliceSingleLine.argtypes = [
    ctypes.POINTER(Point),  # Input points array
    ctypes.c_int,           # Number of points
    ctypes.c_float,         # Width parameter
    ctypes.c_float,         # Smoothing tolerance
    ctypes.POINTER(Point)   # Output points array
]
libSlice.sliceSingleLine.restype = ctypes.c_int  # Returns number of output points

libSlice.removeClosePointsSingleLine.argtypes = [
    ctypes.POINTER(Point),  # Input points
    ctypes.c_int,           # Point count
    ctypes.c_float,         # Minimum distance threshold
    ctypes.POINTER(Point)   # Output buffer
]
libSlice.removeClosePointsSingleLine.restype = ctypes.c_int






################################################################
#                     PYTHON METHODS
################################################################



def removeClosePointsSingleLine(polys, min_dist, plot=False):
    """
    Remove closely spaced points along a single open polygon line using a C-accelerated routine.

    This function reduces points along a single polyline by eliminating
    points that are closer than a minimum distance threshold. Useful for optimizing
    laser path precision and reducing noise in geometry.

    Args:
        polys (list of (float, float)): Input list of (x, y) points forming a single open polyline.
        min_dist (float): Minimum allowed distance between consecutive points.
        plot (bool): Unused; included for interface compatibility (may support plotting later).

    Returns:
        list of (float, float): Filtered polyline with close points removed.
    """
    outline = np.round(polys, 3).tolist() 
    PointArray = Point * len(outline)
    in_points = PointArray(*(Point(x, y) for x, y in outline))
    out_points = PointArray()

    n_ret = libSlice.removeClosePointsSingleLine(
        in_points,
        len(outline),
        c_float(min_dist),
        out_points
    )

    singleLine = [(out_points[i].x, out_points[i].y) for i in range(n_ret)]

    """
    python alternative much slower

        arr = np.array(polys)
        if len(arr) < 2:
            return polys
        
        if (len(arr) == 4 and not np.allclose(arr[0], arr[-1])) or (len(arr) == 5 and np.allclose(arr[0], arr[-1])):
            dists = np.linalg.norm(arr[:, None] - arr[None, :], axis=2)
            max_dist = np.max(dists)
            min_dist = max_dist-0.1

        tree = KDTree(arr)
        pairs = tree.query_pairs(min_dist)
        keep = np.ones(len(arr), dtype=bool)
        
        for i, j in pairs:
            if keep[i] and keep[j]:
                keep[j] = False
        
        filtered = arr[keep]
    """
    return singleLine






def removeClosePoints(points, min_dist, printPoints=False, plot=False):  # Use only when the c function dont work
    """
    Remove closely spaced points from a polygon while preserving alignment along straight lines.

    This function filters out points that are closer than `min_dist` to previously accepted points,
    while preserving key points aligned horizontally or vertically with their neighbors. It is a 
    fallback method when the C-accelerated version fails or is unavailable.

    Args:
        points (list of (float, float)): List of (x, y) coordinates representing a polygon or path.
        min_dist (float): Minimum distance allowed between distinct points.
        printPoints (bool): If True, prints debug messages about preserved or removed points.
        plot (bool): If True, plots the original and filtered polygons for visual comparison.

    Returns:
        list of (float, float): Filtered list of points with redundant ones removed, while keeping
        aligned structure where possible.
    """
    filtered = []
    preserved_line_points = set() 

    for i, p in enumerate(points):
        too_close = False

        # Check distance to existing filtered points
        for f in filtered:
            if distance(p, f) < min_dist:
                too_close = True
                break

        # Check alignment with previous and next
        prev = points[i - 1] if i > 0 else None
        next = points[i + 1] if i < len(points) - 1 else None

        aligned = False
        if prev and (p[0] == prev[0] or p[1] == prev[1]):
            aligned = True
        if next and (p[0] == next[0] or p[1] == next[1]):
            aligned = True

        # Force-keep aligned points (preserve lines)
        if aligned:
            if printPoints:
                print(f"Preserved aligned point: {p}")
            preserved_line_points.add(p)
            too_close = False

        if not too_close:
            filtered.append(p)

    final = []
    for p in filtered:
        near_line = any(distance(p, lp) < min_dist for lp in preserved_line_points)
        if p in preserved_line_points or not near_line:
            final.append(p)
        
        if not (p in preserved_line_points or not near_line) and printPoints:
            print(f"Removed point near preserved line: {p}")

    if plot and len(points) > 1:
        plotPolyAfterRemovePoints(poly=final, points=points, finalLenght=len(final), minDist=min_dist)

    return final





def removeClosePointsAndMerge(polys, min_dist, printPoints=False): 
    """
    Remove close points across multiple polygons and return a single merged polygon.

    Args:
        polys: list of list-of-(x, y) polygons
        min_dist: distance threshold for point removal

    Returns:
        A single polygon (list of (x, y)), closed if needed
    """
    merged = []

    for poly in polys:

        if not poly or len(poly) < 2:
            continue

        was_closed = poly[0] == poly[-1]
        cleaned = removeClosePoints(poly, min_dist, plot=False)

        if was_closed and cleaned and cleaned[0] != cleaned[-1]:
            cleaned.append(cleaned[0])

        merged.extend(cleaned)

    return merged




def reorderPolyPoints(polygon, direction='NORTHEAST'):
    """
    Reorder polygon points to start from a corner closest to a given compass direction.

    This function selects a starting point based on the specified direction (e.g., 'NORTHEAST')
    and rotates the polygon's point list accordingly. Ensures the polygon remains closed by 
    reappending the starting point at the end.

    Args:
        polygon (list of (float, float)): List of (x, y) coordinates representing a closed polygon.
        direction (str): Preferred starting corner. One of: 'NORTHWEST', 'NORTHEAST', 'SOUTHWEST', 'SOUTHEAST'.

    Returns:
        list of (float, float): Reordered polygon with the starting point adjusted to match the given direction.
        str: "FAIL" if the input is invalid or direction is unsupported.
    """
    if len(polygon) < 4 :
        if polygon[0] != polygon[-1]:
            return "FAIL"

    # Remove closing point for processing
    polygon = polygon[:-1]

    # Direction mapping
    direction_map = {
        'NORTHWEST':  ('left', 'top'),
        'NORTHEAST':  ('right', 'top'),
        'SOUTHWEST':  ('left', 'bottom'),
        'SOUTHEAST':  ('right', 'bottom')
    }

    if direction not in direction_map:
        return "FAIL"

    primary, secondary = direction_map[direction]

    # Sort by primary and secondary
    def sort_key(p):
        primary_val = p[0] if primary == 'left' else -p[0]
        secondary_val = p[1] if secondary == 'bottom' else -p[1]
        return (primary_val, secondary_val)

    best_index = min(range(len(polygon)), key=lambda i: sort_key(polygon[i]))

    # Reorder starting from best point
    reordered = polygon[best_index:] + polygon[:best_index]
    reordered.append(reordered[0])  # Close the polygon again

    return reordered





def smooth_and_densify(points, step=0.1):
    """
    Smooths and densifies a polygon by interpolating curves and preserving straight segments.

    Args:
        points (list of tuple): List of (x, y) points defining the polygon.
        step (float): Target spacing for densified points (default: 0.1).

    Returns:
        list of tuple: Smoothed and densified (x, y) points, closed if input is closed.
    """
    points = np.array(points)

    # Estimate resolution based on average spacing vs. desired step
    avg_dist = average_distance(points)
    if avg_dist == 0:
        return points.tolist()
    resolution = int(np.ceil(avg_dist / step) * len(points))

    segments = []
    current_segment = [points[0]]

    for i in range(1, len(points)):
        prev, curr = points[i - 1], points[i]
        if is_axis_aligned(prev, curr):
           if len(current_segment) > 1:
               segments.append(('curve', np.array(current_segment)))
           segments.append(('line', np.array([prev, curr])))
           current_segment = [curr]
        else:
            current_segment.append(curr)

    # Wrap-around check
    if not np.allclose(points[0], points[-1]):
        current_segment.append(points[0])
    if len(current_segment) > 1:
        segments.append(('curve', np.array(current_segment)))

    # Interpolate and collect all segments
    densified = []

    for seg_type, seg_points in segments:
        if seg_type == 'line':
            densified.extend(seg_points.tolist())
        else:  # 'curve'
            x, y = seg_points[:, 0], seg_points[:, 1]
            t = np.linspace(0, 1, len(seg_points))
            try:
                tck, _ = interpolate.splprep([x, y], s=0, per=False)
                t_dense = np.linspace(0, 1, resolution // len(segments))
                x_dense, y_dense = interpolate.splev(t_dense, tck)
                curve = np.vstack([x_dense, y_dense]).T.tolist()
                densified.extend(curve)
            except:
                # Fallback to original if interpolation fails
                densified.extend(seg_points.tolist())

    # Ensure closure
    if densified[0] != densified[-1]:
        densified.append(densified[0])

    return densified



def densify_L_shapes(polygon, STEPFORSMOOTH):
    """
    Adds points to long axis-aligned segments of a polygon, preserving 3-decimal precision.

    Args:
        polygon: List of (x, y) points defining the polygon
        STEPFORSMOOTH: Target spacing for added points

    Returns:
        List of (x, y) points with densified straight segments
    
    TODO:
        Function is under development and not fully functional
    """

    if len(polygon) < 2:
        return polygon
    
    new_points = [polygon[0]]  # Start with first point (already rounded to 3 decimals)
    
    for i in range(1, len(polygon)):
        prev = np.array(polygon[i-1])
        curr = np.array(polygon[i])
        dist = np.linalg.norm(curr - prev)
        
        # Only process if distance exceeds threshold and is axis-aligned
        if dist > 3*STEPFORSMOOTH and (prev[0] == curr[0] or prev[1] == curr[1]):
            # Calculate number of points to add (max 10 steps)
            #num_points = min( int(10/STEPFORSMOOTH), int(dist / STEPFORSMOOTH))
            num_points = int(dist / STEPFORSMOOTH*10)
            
            # Generate intermediate points with exact STEPFORSMOOTH spacing
            for j in range(1, num_points + 1):
                ratio = min(1, (j * STEPFORSMOOTH) / dist)
                new_point = prev + ratio * (curr - prev)
                # Round to 3 decimals immediately
                new_points.append((round(new_point[0], 3), round(new_point[1], 3)))
        
        # Always add the original point (already rounded)
        new_points.append(tuple(polygon[i]))
    
    return new_points