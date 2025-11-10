"""
Polygon Deduplication Module

Provides functionality to remove duplicate polygons from a list while preserving order.
Uses exact coordinate matching with optional tolerance for floating-point comparisons.

Key Functions:
- removeEqualPolygons: Main public interface for deduplication
- _arePolygonsEqual: Internal comparison helper (not public API)
"""



# --------------------------
#     INCLUDES
# --------------------------

from include.constants import FAIL
from utils.visualization import plotPolygons



# --------------------------
#      PUBLIC METHODS
# --------------------------

def removeEqualPolygons(polygons, tolerance, plot=False):
    """Remove duplicate polygons.
    Args:
        polygons: List of polygons where each polygon is a list of (x,y) tuples
        
    Returns:
        List of unique polygons in original order
    """
    unique = []
    
    for poly in polygons:

        found_duplicate = False

        for existing in unique:
            if _arePolygonsEqual(poly, existing, tolerance):
                found_duplicate = True
                break

        if not found_duplicate:
            unique.append(poly)

    if(not unique):
        return FAIL

    if(plot):
        plotPolygons(unique)
        print(f"Original number of Polygons:                      {len(polygons)}")
        print(f"Number of polygons after remove repeted polygons: {len(unique)}")

    return unique





# --------------------------
#      PRIVATE METHODS
# --------------------------

def _arePolygonsEqual(poly1, poly2, tolerance=1e-6):
    """Check if two polygons are identical within tolerance.
    
    Args:
        poly1: First polygon as [(x1,y1), (x2,y2), ...]
        poly2: Second polygon with same format
        tolerance: Allowed coordinate difference
        
    Returns:
        True if polygons match, False otherwise
    """
    
    if not poly1 or not poly2:
        return FAIL
    
    # Early exit if vertex counts differ
    if len(poly1) != len(poly2):
        return False
    
    # Compare each corresponding vertex
    for (x1, y1), (x2, y2) in zip(poly1, poly2):
        if abs(x1 - x2) > tolerance:
            return False
        if abs(y1 - y2) > tolerance:
            return False
    
    return True  # All vertices matched

    