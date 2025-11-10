

################################################################
#             Methods contained in this file
################################################################

"""
polygonMinWidth(poly, tol=0.001, max_iter=30, plot = False)
polygonWidth(points, tol=0.001, max_iter=30)
addDeformations(poly, printPoly=False)
determine_start_direction(polygon)
is_axis_aligned(p1, p2, tol=1e-8)
average_distance(points)
distance(p1, p2)
"""

################################################################
#                          INCLUDES
################################################################

import numpy as np
import math

from shapely.geometry    import Polygon
from scipy.spatial       import ConvexHull

from include.constants   import FAIL, MIN_AREA_RATIO
from utils.visualization import plotPolyOffsetVsOriginal, printPolyTypeShaply

################################################################
#                     PYTHON METHODS
################################################################


def polygonMinWidth(poly, tol=0.001, max_iter=30, plot = False):
    """
    Estimate the minimal width of a polygon using inward offsetting (shrinking).

    This function performs a binary search to find the maximum inward buffer distance
    before the polygon either fragments, becomes invalid, or loses significant area.
    It is especially useful for detecting narrow features or estimating linewidth in
    L-shaped or non-convex polygons.

    Args:
        poly (list of (float, float) or shapely.Polygon): Input polygon to evaluate.
        tol (float): Convergence tolerance in microns for binary search (default: 0.001).
        max_iter (int): Maximum number of iterations (default: 30).
        plot (bool): If True, plots the original and offset polygon and prints estimated width.

    Returns:
        float: Estimated minimum width of the polygon (in same units as input), rounded to 2 decimals.
    """
    if not isinstance(poly, Polygon):
        poly = Polygon(poly)

    if not poly.is_valid:
        poly = poly.buffer(0)

    original_area = poly.area
    low = 0.0
    minx, miny, maxx, maxy = poly.bounds
    high = min((maxx - minx), (maxy - miny)) / 2.0

    for _ in range(max_iter):
        mid = (low + high) / 2.0
        try:
            shrunk = poly.buffer(-mid)
        except:
            shrunk = Polygon()

        if (             # Too much loss or disconnected → back off
            shrunk.is_empty or
            not shrunk.is_valid or
            shrunk.area < MIN_AREA_RATIO * original_area or
            shrunk.geom_type == 'MultiPolygon'
        ):
            high = mid
        else:
            low = mid             # Still valid and intact → can go further

        if (high - low) < tol:
            break

    estimated_width = 2 * low

    if plot:
        offset_geom =  poly.buffer(-low)
        plotPolyOffsetVsOriginal(poly, offset_geom)
        print(f"Estimated poly width: {round(estimated_width, 2)}")

    return round(estimated_width, 2)




def polygonWidth(points, tol=0.001, max_iter=30):
    """
    Estimate the minimal width of any closed polygon by finding the largest
    inward buffer (negative offset) before the shape disappears.

    Args:
        points (list of (x, y)): Closed polygon (first==last).
        tol (float): Tolerance in μm for stopping criterion.
        max_iter (int): Maximum binary search iterations.

    Returns:
        float: Estimated width (μm), rounded to 2 decimals.
    """

    if isinstance(points, Polygon): # Build and “clean” the polygon
        geom = points
    else:
        geom = Polygon(points)
    

    if not geom.is_valid:
        geom = geom.buffer(0)
    
    minx, miny, maxx, maxy = geom.bounds # Compute upper bound: half the minimal bounding box side
    high = min((maxx - minx), (maxy - miny)) / 2.0
    low = 0.0

    # Binary search for max r where buffer(-r) non-empty
    for _ in range(max_iter):
        mid = (low + high) / 2.0
        try:
            shrunk = geom.buffer(-mid)
        except:
            shrunk = Polygon() # Sometimes buffer fails on very tiny shapes

        if shrunk.is_empty: high = mid  # Too big: shrink radius
        else: low = mid                 # Still non-empty: can erode more

        if (high - low) < tol: break

    estimated_width = 2 * low

    return round(estimated_width, 2)





def addDeformations(poly, printPoly=False):
    """
    Convert a flat list of (x, y) points into a Shapely Polygon, with optional hole detection.

    This function attempts to segment the input point list into an outer boundary and
    a single interior hole (if present), and builds a `shapely.Polygon` accordingly. If the
    structure is ambiguous or invalid (e.g. not closed or too short), it falls back to
    building a basic Polygon from the full input.

    Args:
        poly (list of (float, float)): Flat list of points forming a polygon, optionally with one hole.
        printPoly (bool): If True, prints the resulting Shapely polygon using `printPolyTypeShaply`.

    Returns:
        shapely.Polygon: Constructed polygon, with or without a hole.
        str: FAIL if the input is too short to form a valid polygon.
    """

   
    if len(poly) < 4:  # see if its not  a polygon
        return FAIL 

    
    else: #is a poly
        startOuterPoly = poly[0]
        endOuterPolyIndex = poly.index(startOuterPoly, 1) 

        if( not endOuterPolyIndex or endOuterPolyIndex+1 == len(poly)): #the polygon is not close or the polygon don't have holes
           processed_polygons = Polygon(poly)


        else:  #the poly have holes
            outer = poly[0:endOuterPolyIndex+1]
            startHolePolyIndex = endOuterPolyIndex+1
            startHolePoly = poly[startHolePolyIndex]
            
            while(1):
                if(startHolePolyIndex == len(poly) or startHolePoly != poly[startHolePolyIndex]):
                    break
                startHolePolyIndex +=1

            endOuterHoleIndex = poly.index(startHolePoly, startHolePolyIndex)
            
            if( not endOuterHoleIndex or endOuterHoleIndex+1 == len(poly) or startHolePolyIndex == len(poly) ): #the hole is not well defined or closed
                processed_polygons = Polygon(poly)
            

            else:  #append the polygon with holes
                holes = poly[startHolePolyIndex-1 : endOuterHoleIndex+1]
                processed_polygons = Polygon(shell=outer, holes=[holes])


    if printPoly:
        printPolyTypeShaply(processed_polygons)

    return processed_polygons





def determine_start_direction(polygon):
    """
    Determine the optimal starting direction for processing a polygon.

    This function analyzes the geometric shape of a polygon to decide a logical starting
    corner: 'NORTHWEST', 'NORTHEAST', 'SOUTHWEST', or 'SOUTHEAST'. It handles special
    cases like L-shaped polygons by evaluating the relative lengths of vertical and
    horizontal segments. For more balanced shapes, it uses convex hull and centroid
    analysis to pick a topmost or bottommost anchor point.

    Args:
        polygon (list of (float, float)): A list of (x, y) tuples defining the polygon,
                                        including a closing point at the end.

    Returns:
        str: One of {'NORTHWEST', 'NORTHEAST', 'SOUTHWEST', 'SOUTHEAST'} indicating the best starting corner.
    """
    points = np.array(polygon[:-1])  # Remove closing point
    x_range = np.ptp(points[:,0])     # Special case for L-shapes: check if we have long horizontal+vertical segments
    y_range = np.ptp(points[:,1])
    
    # If clearly L-shaped (one dominant horizontal and one vertical segment)
    if x_range > 2*y_range:  # Much wider than tall
        # Find which vertical leg is longer
        left_points = points[points[:,0] < np.median(points[:,0])]
        right_points = points[points[:,0] > np.median(points[:,0])]
        
        if len(left_points) > len(right_points):
            return 'SOUTHWEST' if np.mean(left_points[:,1]) < np.mean(points[:,1]) else 'NORTHWEST'
        else:
            return 'SOUTHEAST' if np.mean(right_points[:,1]) < np.mean(points[:,1]) else 'NORTHEAST'
    
    elif y_range > 2*x_range:  # Much taller than wide
        # Find which horizontal leg is longer
        bottom_points = points[points[:,1] < np.median(points[:,1])]
        top_points = points[points[:,1] > np.median(points[:,1])]
        
        if len(bottom_points) > len(top_points):
            return 'SOUTHWEST' if np.mean(bottom_points[:,0]) < np.mean(points[:,0]) else 'SOUTHEAST'
        else:
            return 'NORTHWEST' if np.mean(top_points[:,0]) < np.mean(points[:,0]) else 'NORTHEAST'
    
    # Default convex hull analysis for non-L shapes
    hull = ConvexHull(points)
    hull_points = points[hull.vertices]
    topmost = hull_points[np.argmax(hull_points[:,1])]
    bottommost = hull_points[np.argmin(hull_points[:,1])]
    
    if topmost[0] < np.median(points[:,0]):
        return 'NORTHWEST'
    elif bottommost[0] < np.median(points[:,0]):
        return 'SOUTHWEST'
    else:
        return 'SOUTHEAST' if bottommost[1] < np.median(points[:,1]) else 'NORTHEAST'
    


def is_axis_aligned(p1, p2, tol=1e-8):
    """
    Check if the line segment between two points is axis-aligned.

    Determines whether the line formed by two points is either perfectly vertical
    or horizontal within a small tolerance.

    Args:
        p1 (tuple): First point as (x, y).
        p2 (tuple): Second point as (x, y).
        tol (float): Tolerance for floating-point comparison (default: 1e-8).

    Returns:
        bool: True if the segment is axis-aligned (vertical or horizontal), False otherwise.
    """
    return abs(p1[0] - p2[0]) < tol or abs(p1[1] - p2[1]) < tol





def average_distance(points):
    """
    Calculate the average distance between consecutive points in a list.

    Args:
        points (list of tuple): A list of (x, y) coordinate pairs.

    Returns:
        float: The mean Euclidean distance between adjacent points.
            Returns 1.0 if fewer than 2 points are provided.
    """
    distances = [np.linalg.norm(np.array(points[i+1]) - np.array(points[i])) for i in range(len(points)-1)]
    return np.mean(distances) if distances else 1.0




def distance(p1, p2):
    """
    Calculates the Euclidean distance between two points.

    Args:
        p1 (tuple): First point as (x, y).
        p2 (tuple): Second point as (x, y).

    Returns:
        float: Euclidean distance between p1 and p2.
    """
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

