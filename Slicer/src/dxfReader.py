"""
DXF File Reader Module

Handles reading and basic processing of DXF files into polygon representations.

Responsibilities:
- Loading DXF files
- Extracting geometric entities
- Converting to simplified polygons
"""



# --------------------------
#     INCLUDES
# --------------------------

import ezdxf
from ezdxf.addons import geo
from utils.visualization import plotPolygons, printPoints
from include.constants import FAIL, CANNOT_APROXIMATE, NOT_ENOUGH_POINTS




# --------------------------
#      PUBLIC METHODS
# --------------------------

def getEntityMap(filename):
    """Load and parse a DXF file, returning its modelspace.
    
    Args:
        filename: Path to the DXF file
        
    Returns:
        ezdxf.modelspace.ModelSpace: The DXF modelspace object
        bool: FAIL if reading fails
    """
    try:
        doc = ezdxf.readfile(filename)
        msp = doc.modelspace()
        return msp
  
    except (IOError, ezdxf.DXFStructureError) as e:
        return FAIL
    


def getAllPolygons(msp, step, printPoint=False, plot=False):
    """Extract polygons from DXF modelspace with specified resolution.
    
    Args:
        msp: Modelspace object from get_entity_map()
        step: Resolution step size for polygon approximation
        print_points: Debug flag to print point coordinates
        plot: Debug flag to plot polygons
        
    Returns:
        list: List of polygon point lists
        bool: Fail if there is zero polygons
    """
    polygons = []

    for entity in msp:
        points = _aproximateGeometry(entity, step)

        if points is CANNOT_APROXIMATE:
            points = _polygonWhitoutAproximation(entity)

        if points is not NOT_ENOUGH_POINTS and points is not CANNOT_APROXIMATE: 
            if printPoint:
                printPoints(points)
                
            polygons.append(points)
    

    if not polygons:
        return FAIL
    
    else:
        if plot:
            plotPolygons(polygons)

        return polygons





# --------------------------
#      PRIVATE METHODS
# --------------------------

def _aproximateGeometry(entity, step):
    """Internal helper to approximate entity geometry.
    
    Args:
        entity: DXF entity
        step: Approximation step size
        
    Returns:
        list: List of (x,y) points
        str: CANNOT_APPROXIMATE on failure
        str: NOT_ENOUGH_POINTS if <2 points
    """

    try:
        
        shape = geo.proxy_from_dxf_entity(entity)
        if shape is None:
            return CANNOT_APROXIMATE
        
        points = shape.approximate(step)
               
        if hasattr(shape, 'closed') and shape.closed and len(points) > 1:
            if points[0] != points[-1]:
                points.append(points[0])
                
        return points if len(points) >= 2 else NOT_ENOUGH_POINTS
        
    except Exception as e:
        return CANNOT_APROXIMATE


def _polygonWhitoutAproximation(entity):
    """Fallback extraction for unsupported entities.
    
    Args:
        entity: DXF entity (LWPOLYLINE or POLYLINE)
        
    Returns:
        list: List of (x,y) points
        str: NOT_ENOUGH_POINTS if <2 points
        bool: FAIL for unsupported entity types
    """

    etype = entity.dxftype()
    # existing LWPOLYLINE / POLYLINE handling
    if etype in ['LWPOLYLINE', 'POLYLINE']:
        points = []
        is_closed = False

        if etype == 'LWPOLYLINE':
            is_closed = entity.closed
            for vertex in entity:
                points.append((vertex[0], vertex[1]))

        else: # POLYLINE
            is_closed = bool(entity.dxf.flags & 1)
            for vertex in entity.vertices:
                points.append((vertex.dxf.location[0], vertex.dxf.location[1]))

        if is_closed and len(points) > 2 and points[0] != points[-1]:
            points.append(points[0])

        if points and len(points) >= 2:
            return points
        else:
            return NOT_ENOUGH_POINTS

    # handle simple LINE -> two points
    if etype == 'LINE':
        start = (entity.dxf.start[0], entity.dxf.start[1])
        end = (entity.dxf.end[0], entity.dxf.end[1])
        return [start, end]

    # approximate CIRCLE by sampling
    if etype == 'CIRCLE':
        center = entity.dxf.center
        radius = entity.dxf.radius
        import math
        # sample count based on radius and step-like heuristic
        n = max(12, int(2 * math.pi * radius / max(0.5, radius * 0.1)))
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            pts.append((center[0] + radius * math.cos(a), center[1] + radius * math.sin(a)))
        pts.append(pts[0])
        return pts if len(pts) >= 2 else NOT_ENOUGH_POINTS

    # approximate ARC by sampling between start/end angles
    if etype == 'ARC':
        center = entity.dxf.center
        radius = entity.dxf.radius
        start_angle = float(entity.dxf.start_angle)
        end_angle = float(entity.dxf.end_angle)
        import math
        # normalize and sample
        if end_angle <= start_angle:
            end_angle += 360.0
        span = math.radians(end_angle - start_angle)
        n = max(6, int(abs(radius * span) / 1.0))
        pts = []
        for i in range(n + 1):
            a = math.radians(start_angle) + span * i / n
            pts.append((center[0] + radius * math.cos(a), center[1] + radius * math.sin(a)))
        return pts if len(pts) >= 2 else NOT_ENOUGH_POINTS

    # attempt to extract control/fit points from SPLINE
    if etype == 'SPLINE':
        pts = []
        # ezdxf Spline: try fit_points then control_points
        try:
            fit = getattr(entity, 'fit_points', None)
            if fit:
                for p in fit:
                    pts.append((p[0], p[1]))
            else:
                ctrl = getattr(entity, 'control_points', None)
                if ctrl:
                    for p in ctrl:
                        pts.append((p[0], p[1]))
        except Exception:
            pass

        if pts:
            return pts if len(pts) >= 2 else NOT_ENOUGH_POINTS
        else:
            return FAIL

    # unknown entity types: debug output and FAIL
    print(f"[dxfReader] _polygonWhitoutAproximation: unsupported entity type {etype}, returning FAIL")
    return FAIL



