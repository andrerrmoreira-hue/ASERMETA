"""
Polygon Grouping Module

Groups polygons based on connectivity for Direct Laser Writing (DLW) system processing.
Supports visualization and debugging of grouped polygons.

Key Functions:
- groupPolygons: Main interface for grouping connected polygons
"""


# --------------------------
#     INCLUDES
# --------------------------

from include.constants    import FAIL
from utils.visualization  import plotPolyGroups, printPolyGroups
from utils.polyConnection import isPolyConnect


# --------------------------
#      PUBLIC METHODS
# --------------------------

def groupPolygons(polygons, tolerance = 0.01, printGroups=False, plot=False):
    """
    Groups polygons based on connectivity for optimized laser path planning.

    Args:
        polygons: List of polygons, each a list of (x, y) points
        printGroups: If True, prints group and polygon details
        plot: If True, visualizes grouped polygons with unique colors

    Returns:
        List of polygon groups, each containing connected polygons
    """

    groups = []
    used_indices = set()

    for idx in range(len(polygons)):
        print(f"{idx}/{len(polygons)}")
        if idx in used_indices:
            continue

        group_indices = [idx]
        used_indices.add(idx)
        i = 0
        while i < len(group_indices):
            current_idx = group_indices[i]
            for j in range(len(polygons)):
                if j in used_indices:
                    continue
                result = isPolyConnect(polygons[current_idx], polygons[j], tolerance)
                if result is not FAIL:
                    shared_points, conn_type = result
                    if conn_type == 1 or conn_type == -1:
                        group_indices.append(j)
                        used_indices.add(j)
            i += 1

        group = [polygons[i] for i in group_indices]
        groups.append(group)

    if printGroups:
        printPolyGroups(groups)
        for g_idx, group in enumerate(groups):
            print(f"\nGroup {g_idx + 1}:")
            for p_idx, poly in enumerate(group):
                print(f"  Polygon {p_idx + 1}:")
                for point in poly:
                    print(f"    {point}")

    if plot:
        plotPolyGroups(groups)

    return groups

