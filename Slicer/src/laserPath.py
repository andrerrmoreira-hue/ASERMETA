"""
Laser Path Generation Module

Generates optimized laser paths for groups of polygons in a Direct Laser Writing (DLW) system.
Handles offset path creation and visualization for laser processing.

"""

# --------------------------
#     INCLUDES
# --------------------------

from utils.laserPathGeneration import polyLaserPath
from utils.visualization       import plotLaserPathByGroups
from include.constants        import FAIL

# --------------------------
#      PUBLIC METHODS
# --------------------------

def laserPath(polyGroups, beamDiameter, densifyStep, sobrePosition, finalResolution,  plot=False):
    """
    Generates laser paths for groups of polygons in a DLW system.

    Args:
        polyGroups (list): List of polygon groups, each containing lists of (x, y) points.
        beamDiameter (float): Laser beam diameter (microns).
        plot (bool): If True, visualizes original and offset paths.

    Returns:
        list: List of offset polygon groups, each containing laser path points.
    """
    offsetGroups = []

    for group_index, group in enumerate(polyGroups):
        offset_group = []
        for poly_index, polygon in enumerate(group):
            offset_poly = polyLaserPath(polygon, beamDiameter, densifyStep, sobrePosition, finalResolution)
            if offset_poly is not FAIL:
                offset_group.append(offset_poly)
            else:
                print(f"[WARNING] Group {group_index + 1}, Polygon {poly_index + 1} could not be offset.")
        if offset_group:
            offsetGroups.append(offset_group)


    if plot:
        plotLaserPathByGroups(polyGroups, offsetGroups)

    return offsetGroups








