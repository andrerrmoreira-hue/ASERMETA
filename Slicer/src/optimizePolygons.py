
"""
Polygon Optimization Module

Optimizes polygon groups reordering points and sorting groups
for efficient laser path planning. Supports visualization of optimized polygons.

"""


# --------------------------
#     INCLUDES
# --------------------------
from utils.visualization        import plotPolyGroupsOptimized
from utils.laserPathProcessing  import reorderPolyPoints
from utils.polyConnection       import extendConnectedPolygons
from include.constants          import NORTHWEST


# --------------------------
#      PUBLIC METHODS
# --------------------------

def optimizePolygons(polyGroups, laserBeamDiameter, tolerance, plot=False):
    """
    Optimizes polygon groups by reordering points and sorting for efficient laser paths.

    Args:
        polyGroups: List of polygon groups, each a list of (x, y) point lists
        laserBeamDiameter: Laser beam diameter (microns)
        plot: If True, visualizes optimized polygon groups

    Returns:
        List of optimized polygon groups
    """
    optimizedGroups = []

    for group_index in range(len(polyGroups)):
        for poly_index in range(len(polyGroups[group_index])):
            reordered = reorderPolyPoints(polyGroups[group_index][poly_index], direction=NORTHWEST)
            if reordered != "FAIL":
                polyGroups[group_index][poly_index] = reordered


    for group in polyGroups:
        if len(group) <= 1:
            optimizedGroups.append(group)
            continue

        # Sort based on the x (and y for tie-breaker) of the first point in each polygon
        sorted_group = sorted(group, key=lambda poly: (poly[0][0], poly[0][1]))
        optimizedGroups.append(sorted_group)


    optimizedGroups = extendConnectedPolygons(optimizedGroups, tolerance, laserBeamDiameter)

    if plot:
        plotPolyGroupsOptimized(optimizedGroups)

    return optimizedGroups