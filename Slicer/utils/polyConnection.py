
################################################################
#             Methods contained in this file
################################################################

"""
isPolyConnect(poly1, poly2, tolerance=0.1)
extendConnectedPolygons(groups, laserBeamDiameter=1)
"""

################################################################
#                          INCLUDES
################################################################

import numpy as np

from shapely             import Point, LineString

from include.constants   import FAIL


################################################################
#                     PYTHON METHODS
################################################################


def isPolyConnect(poly1, poly2, tolerance=0.1):
    """
    Return the two connection points between poly1 and poly2,
    and a flag indicating their relative size:
    -   1 if poly1 is larger than poly2,
    -  -1 if poly1 is smaller than poly2,
    -   0 if they are equal in size.
    """

    def find_matches(passive_pts, active_pts):
        matches = []
        # Build edge list of active polygon
        edges = [
            LineString([active_pts[i], active_pts[(i+1) % len(active_pts)]])
            for i in range(len(active_pts))
        ]
        for pt in passive_pts:
            p = Point(pt)
            for edge in edges:
                if edge.distance(p) <= tolerance:
                    matches.append(pt)
                    break  # no need to test this point against other edges
        # Deduplicate while preserving order
        seen = set()
        unique = []
        for m in matches:
            if m not in seen:
                seen.add(m)
                unique.append(m)
        return unique

    def share_two_edges(poly1, poly2):
        """
        Check if poly1 and poly2 share exactly two vertices. 
        If they do, return the shared vertices.
        """
        shared_points = []
        
        # Check each vertex of poly1 and see if it exists in poly2
        for pt1 in poly1:
            if pt1 in poly2:
                shared_points.append(pt1)
        
        return shared_points

    # 1) Check if poly1 and poly2 share exactly two edges
    shared_points = share_two_edges(poly1, poly2)
    if len(shared_points) == 2:
        return shared_points, 0  # Return the two points and a flag indicating perfect connection

    # 2) Try poly1 passive vs poly2 active
    m1 = find_matches(poly1, poly2)
    if len(m1) >= 2:
        return m1[:2], -1  # poly1 is larger than poly2

    # 3) Swap: poly2 passive vs poly1 active
    m2 = find_matches(poly2, poly1)
    if len(m2) >= 2:
        return m2[:2], 1  # poly2 is smaller than poly1

    return FAIL  # No connection found





def extendConnectedPolygons(groups, tolerance=0.01, laserBeamDiameter=1):
    """
    Extends connected polygons along shared edges by laser beam diameter.

    Args:
        groups: List of polygon groups, each a list of (x, y) point lists
        laserBeamDiameter: Laser beam diameter for extension (microns, default: 1)

    Returns:
        List of modified polygon groups with extended points
    """
    for group in groups:
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                result = isPolyConnect(group[i], group[j], tolerance)
                if result is FAIL:
                    continue
                shared_points, conn_type = result

                if conn_type == 0:
                    continue  # skip already-merged or too-close shapes

                if len(shared_points) < 2:
                    continue  # need a line segment

                p1, p2 = shared_points[0], shared_points[1]
                p1, p2 = extend_point_along_normal(p1, p2, laserBeamDiameter)

                if conn_type == -1:
                    # Extend polygon i
                    new_poly = []
                    for pt in group[i]:
                        if pt in shared_points:
                            if pt == shared_points[0]:
                                new_poly.append(p1)
                            elif pt == shared_points[1]:
                                new_poly.append(p2)
                        else:
                            new_poly.append(pt)
                    group[i] = new_poly

                elif conn_type == 1:
                    # Extend polygon j in the OPPOSITE direction
                    p1, p2 = extend_point_along_normal(shared_points[0], shared_points[1], -laserBeamDiameter)

                    new_poly = []
                    for pt in group[j]:
                        if pt in shared_points:
                            if pt == shared_points[0]:
                                new_poly.append(p1)
                            elif pt == shared_points[1]:
                                new_poly.append(p2)
                        else:
                            new_poly.append(pt)
                    group[j] = new_poly

    return groups





def extend_point_along_normal(p1, p2, length):
    """
    Extends two points along their perpendicular normal by a specified length.

    Args:
        p1: First point as (x, y) tuple
        p2: Second point as (x, y) tuple
        length: Distance to extend along the normal (microns)

    Returns:
        Tuple of two (x, y) points extended along the normal
    """
    # Vector from p1 to p2
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    # Normal vector (perpendicular)
    normal = np.array([-dy, dx])
    norm = np.linalg.norm(normal)
    if norm == 0:
        return p1, p2  # Avoid division by zero
    normal = (normal / norm) * length
    # Extend both points along the normal
    return (p1[0] + normal[0], p1[1] + normal[1]), (p2[0] + normal[0], p2[1] + normal[1])
