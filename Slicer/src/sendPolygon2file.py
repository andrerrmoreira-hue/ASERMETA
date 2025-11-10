


# --------------------------
#     INCLUDES
# --------------------------
import math
from shapely.geometry import Polygon as ShapelyPolygon, MultiPolygon
from datetime import datetime



# --------------------------
#      PUBLIC METHODS
# --------------------------

def sendPolygons2File(polyGroups, Zheight=0.9, speed=1, filename="commands.txt"):
    
    all_commands = []
    
    for group in polyGroups:
        for polygon in group:
            if len(polygon) < 2:
                continue  # Skip empty or invalid

            cmds = _sendPolygon(points=polygon, Zheight=Zheight, speed=speed, filename=filename)
            all_commands.extend(cmds)

    return all_commands


def sendPolygons2FilePCB(polygons, Zheight, speed, filename):
    """
    For each polygon: write a block with exterior then each interior by calling _sendPolygon.
    Accepts:
      - Shapely Polygon / MultiPolygon
      - plain list/tuple of (x,y) coords (treated as single exterior)
    """
    from shapely.geometry import Polygon as ShapelyPolygon, MultiPolygon

    for poly in polygons:
        if poly is None:
            continue

        # MultiPolygon: treat each part as its own polygon block
        if isinstance(poly, MultiPolygon):
            for part in poly.geoms:
                try:
                    ext_coords = list(part.exterior.coords)
                except Exception:
                    ext_coords = []
                if not ext_coords:
                    continue
                _sendPolygon(ext_coords, Zheight, speed, filename)
                for interior in part.interiors:
                    _sendPolygon(list(interior.coords), Zheight, speed, filename)
            continue

        # Shapely Polygon
        if isinstance(poly, ShapelyPolygon):
            try:
                ext_coords = list(poly.exterior.coords)
            except Exception:
                ext_coords = []
            if not ext_coords:
                continue
            _sendPolygon(ext_coords, Zheight, speed, filename)
            for interior in poly.interiors:
                _sendPolygon(list(interior.coords), Zheight, speed, filename)
            continue

        # Plain list/tuple of coords -> single exterior polygon
        try:
            coords = list(poly)
            if coords and isinstance(coords[0], (list, tuple)) and len(coords[0]) >= 2:
                _sendPolygon(coords, Zheight, speed, filename)
                continue
        except Exception:
            pass

            # unsupported item -> skip
    return filename

# ---------------------------------------------------------------------------
#                           PRIVATE METHODS
# ----------------------------------------------------------------------------


def _sendPolygon(points, Zheight=0.9, speed=1, filename="commmands.txt"):

    if not points or len(points) < 2:
        print("No points found")
        return []

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    curve_id = f"curve_{timestamp}"
    commands = [f"#{curve_id}"]

    first_point = points[0]

    last_pos = _getLastPosition(filename)

    if last_pos:  # If file has previous commands
        last_x, last_y, last_z = last_pos
        if (last_x, last_y, last_z) != (first_point[0], first_point[1], Zheight):  # Only move if not already at start
            sx, sy, sz = _calculateSpeed(x1=last_x, x2=first_point[0], y1=last_y, y2=first_point[1], z1=last_z, z2=Zheight, speed_um=speed)
        

    else:  # Assume origin (0,0)
            sx, sy, sz = _calculateSpeed(x1=0, x2=first_point[0], y1=0, y2=first_point[1], z1=0, z2=Zheight, speed_um=speed)
    

    if(sx<1000):
        sx= 1000
    if(sy<1000):
        sy=1000
    if(sz<1000):
        sz=1000

    commands.append(f"{first_point[0]:.1f},{first_point[1]:.1f},{Zheight:.1f},{sx},{sy},{sz}")
        
    commands.append("LASER_ON")

    prev = first_point
    for point in points[1:]:
        sx, sy, sz = _calculateSpeed(x1=prev[0], x2=point[0], y1=prev[1], y2=point[1], z1=Zheight, z2=Zheight, speed_um=speed)
        commands.append(f"{point[0]:.2f},{point[1]:.2f},{Zheight:.1f},{sx},{sy},{sz}")
        prev = point

    commands.append("LASER_OFF")

    # Write to file (append mode)
    with open(filename, 'a') as f:
        f.write("\n".join(commands) + "\n\n")
    
    return commands


def _getLastPosition(filename="litho_commands.txt"):
    """Read last coordinates from file"""
    try:
        with open(filename, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
        
        # Find last valid coordinate line
        for line in reversed(lines):
            if line.startswith("#") or line in ("LASER_ON", "LASER_OFF"):
                continue
            try:
                parts = line.split(',')
                return tuple(float(x) for x in parts[:3])  # (x,y,z)
            except (ValueError, IndexError):
                continue
    except FileNotFoundError:
        pass
    return None



def _calculateSpeed(x1=0, x2=0, y1=0, y2=0, z1=0, z2=0, speed_um=1000):
    # Convert speed to microns/sec

    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    dz = abs(z2 - z1)

    distance = math.hypot(dx, dy)
    if distance == 0:
        return (0.0, 0.0, 0.0)

    # Timeline for full move
    timeline = distance / speed_um

    speedX = dx / timeline
    speedY = dy / timeline
    speedZ = dz / timeline
    
    speedX = int(round(speedX))
    speedY = int(round(speedY))
    speedZ = int(round(speedZ))
    if speedX==0: speedX=1000
    if speedY==0: speedY=1000
    if speedZ==0: speedZ=1000

    #return (round(speedX, 1), round(speedY, 1), round(speedZ,1))
    return speedX, speedY, speedZ


