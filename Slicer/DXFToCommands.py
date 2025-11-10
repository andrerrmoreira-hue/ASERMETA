"""
DXF to Laser Path Processing Module

Converts DXF files to optimized laser paths for Direct Laser Writing (DLW) systems.
Handles polygon extraction, deduplication, merging, grouping, optimization, and G-code generation.

Key Functions:
- process_dxf1: Main function for processing DXF files to laser paths
"""

# ...existing code...
from copy import deepcopy

def mergePolygonsPCB(polygons, tolerance, plot=False):
    """
    Merge short/2-point polygons (typical KiCad PCB DXF) by chaining
    segments that share endpoints within `tolerance`.

    Input:
        polygons: list of polygons (each polygon is a list of (x,y) tuples)
        tolerance: distance tolerance to consider endpoints equal
    Output:
        merged: list of merged polygons (each is a list of (x,y) tuples, closed: first==last)
    """
    if not polygons:
        return []

    tol2 = float(tolerance) * float(tolerance)
    tol2 = 0

    def pts_equal(a, b):
        return (a[0]-b[0])**2 + (a[1]-b[1])**2 <= tol2

    aux = [list(p) for p in deepcopy(polygons)]
    merged = []

    while aux:
        cur = aux.pop(0)
        chain = list(cur)

        progressed = True
        while progressed:
            progressed = False
            last = chain[-1]
            # look for any polygon in aux that has a point matching last
            for idx, poly in enumerate(aux):
                match_index = None
                for j, pt in enumerate(poly):
                    if pts_equal(last, pt):
                        match_index = j
                        break
                if match_index is None:
                    continue

                p = poly
                # build extension so connection is continuous (skip matched point)
                if match_index == 0:
                    ext = p[1:]
                elif match_index == len(p) - 1:
                    ext = list(reversed(p))[:-1]
                else:
                    rotated = p[match_index:] + p[:match_index]
                    ext = rotated[1:]

                chain.extend(ext)
                aux.pop(idx)
                progressed = True
                break  # restart scanning aux after modification

        # remove consecutive duplicates within tolerance
        cleaned = []
        for pt in chain:
            if not cleaned or not pts_equal(pt, cleaned[-1]):
                cleaned.append(pt)

        # ensure closed polygon (append first if needed)
        if len(cleaned) >= 2 and not pts_equal(cleaned[0], cleaned[-1]):
            cleaned.append(cleaned[0])

        if len(cleaned) >= 2:
            merged.append(cleaned)

    # optional plotting
    if plot:
        try:
            from utils.visualization import plotPolygons
            plotPolygons(merged)
        except Exception:
            pass

    return merged





# ...existing code...
from copy import deepcopy
import math

# Add shapely + plotting helpers
from shapely.geometry import Polygon as ShapelyPolygon
import matplotlib.pyplot as plt
import random

def build_polygons_with_holes(polygons, tolerance=1e-6):
    """
    Convert list-of-pointlists -> list of Shapely Polygons where interiors
    are assigned to the smallest parent that contains them.
    """
    shapes = []
    for pts in polygons:
        if not pts or len(pts) < 3:
            continue
        coords = list(pts[:])
        if coords[0] == coords[-1]:
            coords = coords[:-1]
        try:
            p = ShapelyPolygon(coords)
            if not p.is_valid:
                p = p.buffer(0)
            if p.is_empty:
                continue
            shapes.append(p)
        except Exception:
            continue

    # sort by area ascending
    shapes = sorted(shapes, key=lambda s: abs(s.area))
    buf = tolerance if tolerance and tolerance > 0 else 0.0
    buffered = [s.buffer(buf) if buf > 0 else s for s in shapes]

    parents = [None] * len(shapes)
    for i, s in enumerate(shapes):
        for j in range(i + 1, len(shapes)):
            if buffered[j].contains(s):
                parents[i] = j
                break

    children = {i: [] for i in range(len(shapes))}
    roots = []
    for i, pidx in enumerate(parents):
        if pidx is None:
            roots.append(i)
        else:
            children[pidx].append(i)

    result = []
    for root in roots:
        outer = shapes[root]
        hole_coords = []
        stack = children[root][:]
        while stack:
            ci = stack.pop()
            hole_coords.append(list(shapes[ci].exterior.coords))
            stack.extend(children.get(ci, []))
        try:
            poly = ShapelyPolygon(outer.exterior.coords, holes=hole_coords) if hole_coords else outer
            if not poly.is_valid:
                poly = poly.buffer(0)
            if not poly.is_empty:
                result.append(poly)
        except Exception:
            # fallback: subtract holes
            try:
                poly_minus = outer
                for h in hole_coords:
                    poly_minus = poly_minus.difference(ShapelyPolygon(h))
                if not poly_minus.is_empty:
                    if poly_minus.geom_type == 'Polygon':
                        result.append(poly_minus)
                    else:
                        for g in poly_minus.geoms:
                            result.append(g)
            except Exception:
                continue

    return result


# ...existing code...
def build_polygons_with_holes(polygons, tolerance=1e-6, hole_area_ratio_threshold=0.001, plot=True):
    """
    Build Shapely Polygons from plain polygons, grouping outer shells with interior holes.

    Behavior:
     - Uses containment to build parent/child relationships.
     - For each outer root, descendants at odd relative depth are potential holes.
     - A descendant becomes an actual hole only if its area >= root.area * hole_area_ratio_threshold.
       Small interior features (e.g. text glyphs) are kept as separate polygons instead of holes.
    Args:
      polygons: list of point-lists
      tolerance: buffer tolerance for containment checks
      hole_area_ratio_threshold: min child/parent area ratio to be treated as a hole
      plot: if True plot outer+holes with the same color
    Returns:
      list of Shapely Polygon objects
    """
    from shapely.geometry import Polygon as ShapelyPolygon
    from shapely.ops import unary_union
    from math import fabs

    shapes = []
    for pts in polygons:
        if not pts or len(pts) < 3:
            continue
        coords = list(pts[:])
        if coords[0] == coords[-1]:
            coords = coords[:-1]
        try:
            p = ShapelyPolygon(coords)
            if not p.is_valid:
                p = p.buffer(0)
            if p.is_empty:
                continue
            shapes.append(p)
        except Exception:
            continue

    if not shapes:
        return []

    # sort by area ascending (smallest first)
    shapes = sorted(shapes, key=lambda s: fabs(s.area))
    n = len(shapes)

    # buffered parents for tolerant containment
    buf = tolerance if tolerance and tolerance > 0 else 0.0
    buffered = [s.buffer(buf) if buf > 0 else s for s in shapes]

    # find smallest parent for each shape (parent index > i because shapes sorted ascending)
    parents = [None] * n
    for i in range(n):
        for j in range(i + 1, n):
            try:
                if buffered[j].contains(shapes[i]):
                    parents[i] = j
                    break
            except Exception:
                continue

    # compute root and relative depth for each shape
    root_of = [None] * n
    rel_depth = [0] * n
    for i in range(n):
        cur = i
        depth = 0
        while parents[cur] is not None:
            cur = parents[cur]
            depth += 1
        root_of[i] = cur
        rel_depth[i] = depth

    # collect indices per root
    roots = {}
    for i in range(n):
        r = root_of[i]
        roots.setdefault(r, []).append(i)

    result = []
    used_as_hole = set()

    # build polygons: for each root, attach qualifying odd-depth descendants as holes
    for r_idx, members in roots.items():
        outer = shapes[r_idx]
        hole_coords = []
        for idx in members:
            if idx == r_idx:
                continue
            # relative depth from root:
            depth = rel_depth[idx]
            if depth % 2 == 1:
                # candidate hole: require minimum area ratio to avoid treating small glyphs as holes
                try:
                    if shapes[idx].area >= max(0.0, outer.area * float(hole_area_ratio_threshold)):
                        hole_coords.append(list(shapes[idx].exterior.coords))
                        used_as_hole.add(idx)
                except Exception:
                    continue

        try:
            poly = ShapelyPolygon(outer.exterior.coords, holes=hole_coords) if hole_coords else outer
            if not poly.is_valid:
                poly = poly.buffer(0)
            if not poly.is_empty:
                result.append(poly)
        except Exception:
            # fallback: subtract holes
            try:
                poly_minus = outer
                for h in hole_coords:
                    poly_minus = poly_minus.difference(ShapelyPolygon(h))
                if not poly_minus.is_empty:
                    if poly_minus.geom_type == 'Polygon':
                        result.append(poly_minus)
                    else:
                        for g in poly_minus.geoms:
                            result.append(g)
            except Exception:
                continue

    # any shapes not used as holes and not roots should be added as standalone polygons
    for i in range(n):
        if i in used_as_hole:
            continue
        if root_of[i] == i:
            # already added as root
            continue
        # add as independent polygon (keeps small features like text)
        try:
            poly = shapes[i]
            if not poly.is_empty:
                result.append(poly)
        except Exception:
            continue

    # plotting (outer + holes share same color)
    if plot and result:
        try:
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(figsize=(8, 8))
            ax.set_aspect('equal', 'box')
            cmap = plt.get_cmap('tab20')
            for k, poly in enumerate(result):
                color = cmap(k % 20)
                x, y = poly.exterior.xy
                ax.plot(x, y, color=color, linewidth=1.2)
                ax.fill(x, y, facecolor=color, alpha=0.4, zorder=0)
                for interior in poly.interiors:
                    ix, iy = interior.xy
                    ax.plot(ix, iy, color=color, linewidth=1.2)
                    ax.fill(ix, iy, facecolor='white', zorder=1)
            ax.autoscale_view()
            plt.show()
        except Exception:
            pass

    return result
# ...existing code...


# ...existing code...
from copy import deepcopy
import math
from shapely.geometry import Polygon as ShapelyPolygon, MultiPolygon
import matplotlib.pyplot as plt
import random
# ...existing code...

# ...existing code...
def shrink_exteriors_simple(polys, beamDiameter, plot=False):
    """
    Very simple shrink: for each Shapely Polygon in `polys` perform poly.buffer(-beamDiameter)
    (no binary search, no heuristics). Plot originals (colored) and shrunk exteriors (black).
    Returns list of resulting Shapely geometries (Polygon or None if collapse/failed).
    """
    from shapely.geometry import Polygon as ShapelyPolygon, MultiPolygon
    import matplotlib.pyplot as plt

    if not polys:
        return []

    results = []
    for poly in polys:
        try:
            if poly is None or poly.is_empty:
                results.append(None)
                continue
            # ensure valid
            if not getattr(poly, "is_valid", True):
                poly = poly.buffer(0)
            shr = poly.buffer(-beamDiameter/2)
            if shr is None or shr.is_empty:
                results.append(None)
                continue
            # if multipolygon choose largest part
            if isinstance(shr, MultiPolygon):
                shr = max(shr.geoms, key=lambda g: g.area)
            results.append(shr)
        except Exception:
            results.append(None)

    # plot originals + shrunk overlay
    if(plot):
        fig, ax = plt.subplots(figsize=(8, 8))
        ax.set_aspect('equal', 'box')
        cmap = plt.get_cmap('tab20')
        # originals colored
        for i, poly in enumerate(polys):
            color = cmap(i % 20)
            if poly is None or getattr(poly, "is_empty", True):
                continue
            parts = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
            for part in parts:
                if not hasattr(part, "exterior"):
                    continue
                x, y = part.exterior.xy
                ax.fill(x, y, facecolor=color, alpha=0.35, edgecolor=color)
                ax.plot(x, y, color=color, linewidth=1.0)
                for interior in part.interiors:
                    ix, iy = interior.xy
                    ax.fill(ix, iy, facecolor='white')
                    ax.plot(ix, iy, color=color, linewidth=1.0)
        # shrunk overlay (black)
        for shr in results:
            if shr is None or getattr(shr, "is_empty", True):
                continue
            parts = list(shr.geoms) if isinstance(shr, MultiPolygon) else [shr]
            for part in parts:
                if not hasattr(part, "exterior"):
                    continue
                sx, sy = part.exterior.xy
                ax.plot(sx, sy, color='black', linewidth=2.0)
                for interior in part.interiors:
                    ix, iy = interior.xy
                    ax.plot(ix, iy, color='black', linewidth=2.0)
        ax.autoscale_view()
        plt.show()

    return results
# ...existing code...


def scale_polygons_coords(polygons, scale=1000.0):
    """
    Simple in-place-style mapper: multiply all polygon coordinates by `scale`.
    Expects `polygons` as a list of polygons where each polygon is an iterable of (x,y) pairs.
    Returns a new list with scaled coordinate lists.
    """
    if not polygons:
        return []
    scaled = []
    for poly in polygons:
        if not poly:
            scaled.append(poly)
            continue
        try:
            scaled_poly = [(float(x) * scale, float(y) * scale) for (x, y) in poly]
            scaled.append(scaled_poly)
        except Exception:
            # if format unexpected, keep original to avoid data loss
            scaled.append(poly)
    return scaled



import re
import matplotlib.pyplot as plt

def _parse_xy(line):
    # find numeric tokens (integers or floats, with optional sign)
    nums = re.findall(r'[-+]?\d*\.\d+|[-+]?\d+', line)
    if len(nums) >= 2:
        return float(nums[0]), float(nums[1])
    return None

def plot_laser_path(filename, show_markers=True, marker_size=4):
    """
    Read file and plot path:
      - first numeric value on a data line => X
      - second numeric value => Y
      - segments between LASER_ON .. LASER_OFF -> red
      - other segments -> gray
    """
    segments = []  # list of tuples (mode, [(x,y), ...]) mode is 'ON' or 'OFF'
    current_mode = 'OFF'
    current_points = []

    with open(filename, 'r') as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue

            # Comments / headers start with '#': treat as boundary between curves
            if line.startswith('#'):
                if current_points:
                    segments.append((current_mode, current_points))
                    current_points = []
                continue

            if line == 'LASER_ON':
                # finish the current OFF segment and start a new ON segment
                if current_points:
                    segments.append((current_mode, current_points))
                current_mode = 'ON'
                current_points = []
                continue

            if line == 'LASER_OFF':
                if current_points:
                    segments.append((current_mode, current_points))
                current_mode = 'OFF'
                current_points = []
                continue

            # otherwise try parse as coordinate line
            pt = _parse_xy(line)
            if pt is not None:
                current_points.append(pt)
            # else ignore non-coordinate lines

    # flush last
    if current_points:
        segments.append((current_mode, current_points))

    # Plot
    fig, ax = plt.subplots()
    for mode, pts in segments:
        if not pts:
            continue
        xs, ys = zip(*pts)
        color = 'red' if mode == 'ON' else 'black'
        ax.plot(xs, ys, color=color, linewidth=1)
        if show_markers:
            ax.scatter(xs, ys, c=color, s=marker_size)

    ax.set_aspect('equal', adjustable='datalim')
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_title(f'Laser path: {filename}')
    # create simple legend
    ax.plot([], [], color='red', label='LASER_ON')
    ax.plot([], [], color='black', label='LASER_OFF')
    ax.legend()
    plt.show()


# ...existing code...
import math

def reducePoints(step, polygons):
    """
    Simple fast reducer using an auxiliary array.

    - step: minimum Euclidean distance to keep a point
    - polygons: iterable of polygons where each polygon is either:
        * a plain list/tuple of (x,y) pairs, or
        * a Shapely Polygon (function will use polygon.exterior.coords)
    Returns a list of reduced polygons as lists of (x,y) tuples (closed: first==last).
    Behavior:
      - always keep a point if it shares exactly the same X or Y with the last kept point
      - otherwise keep the point only if distance(last_kept, point) >= step
      - if reduction collapses a polygon (fewer than 4 points) the original polygon coords are returned
    """
    if not polygons:
        return []

    step = float(step)
    step2 = step * step
    out = []

    for poly in polygons:
        try:
            # get coords (support Shapely Polygon or plain list)
            if hasattr(poly, "exterior"):
                coords = list(poly.exterior.coords)
            else:
                coords = list(poly)

            if not coords:
                out.append([])
                continue

            def to_pt(p):
                return (float(p[0]), float(p[1]))

            aux = []
            aux.append(to_pt(coords[0]))  # append first point

            for p in coords[1:]:
                pt = to_pt(p)
                last = aux[-1]

                # keep if same X or same Y
                if pt[0] == last[0] or pt[1] == last[1]:
                    aux.append(pt)
                    continue

                dx = pt[0] - last[0]
                dy = pt[1] - last[1]
                if dx*dx + dy*dy >= step2:
                    aux.append(pt)
                # else: skip point

            # ensure closure
            if aux and aux[0] != aux[-1]:
                aux.append(aux[0])

            # fallback if collapsed
            if len(aux) < 4:
                orig = [to_pt(q) for q in coords]
                if orig and orig[0] != orig[-1]:
                    orig.append(orig[0])
                out.append(orig)
            else:
                out.append(aux)

        except Exception:
            # on error keep original best-effort
            try:
                coords = list(poly)
                fallback = [(float(q[0]), float(q[1])) for q in coords]
                if fallback and fallback[0] != fallback[-1]:
                    fallback.append(fallback[0])
                out.append(fallback)
            except Exception:
                out.append([])

    return out
# ...existing code...


from shapely.geometry import Polygon as ShapelyPolygon, MultiPolygon
from shapely.affinity import translate as shapely_translate
import matplotlib.pyplot as plt
import math

def translate_and_get_bounds(polygons, ref_point=(9000.0, 9000.0), plot=True):
    """
    Find the point with largest X (tie -> largest Y), compute dx,dy to ref_point,
    translate all polygons by (dx,dy), plot originals (gray) and translated (red),
    and return: (translated_polygons, dx, dy, minX, minY, maxX, maxY).

    - polygons: iterable of Shapely Polygon/MultiPolygon or plain coord-lists.
    - ref_point: target (x,y) for the chosen point.
    - plot: show matplotlib plot if True.
    """
    if not polygons:
        return [], 0.0, 0.0, None, None, None, None

    maxX = -10000000
    maxY = -10000000
    tolerance = 200

    for poly in polygons:
        if not poly: continue

        for point in poly:
            x = float(point[0])
            y = float(point[1])

            if (maxX+tolerance) < x:
                maxX = x
                maxY = y   

            if maxX == x:
                if (maxY+tolerance) < y:
                    maxY = y
                    maxX =x


    ref_x, ref_y = float(ref_point[0]), float(ref_point[1])
    dx = ref_x - maxX
    dy = ref_y - maxY

    # build translated polygons preserving types
    translated = []
    for poly in polygons:
        if poly is None:
            translated.append(None); continue
        
        else:
            coords = list(poly)
            new_coords = []
            for p in coords:
                x = float(p[0]) + dx; y = float(p[1]) + dy
                new_coords.append((x, y))
            translated.append(new_coords)


    min_x = translated[0][0][0]
    min_y = translated[0][0][1]
    max_x = translated[0][0][0]
    max_y = translated[0][0][1]

    for poly in translated: #need only bunderie, dont care about point
        if not poly: continue

        for point in poly:
            x = float(point[0])
            y = float(point[1])

            if min_x > x:
                min_x = x
            
            if max_x < x:
                max_x = x

            if min_y > y:
                min_y = y
            
            if max_y < y:
                max_y = y               
                


    # plotting originals + translated
    if plot:
        fig, ax = plt.subplots(figsize=(8,8))
        ax.set_aspect('equal', 'box')
        # originals gray
        for poly in polygons:
            pts = list(poly)
            xs, ys = zip(*[(float(p[0]), float(p[1])) for p in pts])
            ax.plot(xs, ys, color='lightgray', linewidth=1)

        # translated red
        for t in translated:
            pts = list(t)
            xs, ys = zip(*[(float(p[0]), float(p[1])) for p in pts])
            ax.plot(xs, ys, color='red', linewidth=1.5)

        ax.set_xlabel('X'); ax.set_ylabel('Y')
        ax.set_title('Translated polygons (red) — originals (gray)')
        ax.autoscale_view()
        plt.show()

        print(f"min_X: {min_x}, min_Y: {min_y}, max_X: {max_x}, max_Y: {max_y}")

    return translated, dx, dy, min_x, min_y, max_x, max_y



def translate_polygons_coords(polygons, dx, dy):
    """
    Translate simple polygons by (dx, dy).

    Input:
      - polygons: list of polygons, each polygon is an iterable of (x,y) pairs
                  (None entries are preserved)
      - dx, dy: translation offsets (numbers)

    Returns:
      - new list of polygons with translated coordinates (each polygon is a list of (x,y) tuples)
    """
    if not polygons:
        return []

    out = []
    for poly in polygons:
        if poly is None:
            out.append(None)
            continue
        try:
            coords = list(poly)
        except Exception:
            out.append(poly)
            continue

        translated = []
        for p in coords:
            try:
                x = float(p[0]) + dx
                y = float(p[1]) + dy
                translated.append((x, y))
            except Exception:
                # keep original point if it can't be converted
                translated.append(p)
        out.append(translated)
    return out





"""
DXF to Laser Path Processing Module

Converts DXF files to optimized laser paths for Direct Laser Writing (DLW) systems.
Handles polygon extraction, deduplication, merging, grouping, optimization, and G-code generation.

Key Functions:
- process_dxf1: Main function for processing DXF files to laser paths
"""

# ...existing code...
from copy import deepcopy

def mergePolygonsPCB(polygons, tolerance, plot=False):
    """
    Merge short/2-point polygons (typical KiCad PCB DXF) by chaining
    segments that share endpoints within `tolerance`.

    Input:
        polygons: list of polygons (each polygon is a list of (x,y) tuples)
        tolerance: distance tolerance to consider endpoints equal
    Output:
        merged: list of merged polygons (each is a list of (x,y) tuples, closed: first==last)
    """
    if not polygons:
        return []

    tol2 = float(tolerance) * float(tolerance)
    tol2 = 0

    def pts_equal(a, b):
        return (a[0]-b[0])**2 + (a[1]-b[1])**2 <= tol2

    aux = [list(p) for p in deepcopy(polygons)]
    merged = []

    while aux:
        cur = aux.pop(0)
        chain = list(cur)

        progressed = True
        while progressed:
            progressed = False
            last = chain[-1]
            # look for any polygon in aux that has a point matching last
            for idx, poly in enumerate(aux):
                match_index = None
                for j, pt in enumerate(poly):
                    if pts_equal(last, pt):
                        match_index = j
                        break
                if match_index is None:
                    continue

                p = poly
                # build extension so connection is continuous (skip matched point)
                if match_index == 0:
                    ext = p[1:]
                elif match_index == len(p) - 1:
                    ext = list(reversed(p))[:-1]
                else:
                    rotated = p[match_index:] + p[:match_index]
                    ext = rotated[1:]

                chain.extend(ext)
                aux.pop(idx)
                progressed = True
                break  # restart scanning aux after modification

        # remove consecutive duplicates within tolerance
        cleaned = []
        for pt in chain:
            if not cleaned or not pts_equal(pt, cleaned[-1]):
                cleaned.append(pt)

        # ensure closed polygon (append first if needed)
        if len(cleaned) >= 2 and not pts_equal(cleaned[0], cleaned[-1]):
            cleaned.append(cleaned[0])

        if len(cleaned) >= 2:
            merged.append(cleaned)

    # optional plotting
    if plot:
        try:
            from utils.visualization import plotPolygons
            plotPolygons(merged)
        except Exception:
            pass

    return merged





# ...existing code...
from copy import deepcopy
import math

# Add shapely + plotting helpers
from shapely.geometry import Polygon as ShapelyPolygon
import matplotlib.pyplot as plt
import random

def build_polygons_with_holes(polygons, tolerance=1e-6):
    """
    Convert list-of-pointlists -> list of Shapely Polygons where interiors
    are assigned to the smallest parent that contains them.
    """
    shapes = []
    for pts in polygons:
        if not pts or len(pts) < 3:
            continue
        coords = list(pts[:])
        if coords[0] == coords[-1]:
            coords = coords[:-1]
        try:
            p = ShapelyPolygon(coords)
            if not p.is_valid:
                p = p.buffer(0)
            if p.is_empty:
                continue
            shapes.append(p)
        except Exception:
            continue

    # sort by area ascending
    shapes = sorted(shapes, key=lambda s: abs(s.area))
    buf = tolerance if tolerance and tolerance > 0 else 0.0
    buffered = [s.buffer(buf) if buf > 0 else s for s in shapes]

    parents = [None] * len(shapes)
    for i, s in enumerate(shapes):
        for j in range(i + 1, len(shapes)):
            if buffered[j].contains(s):
                parents[i] = j
                break

    children = {i: [] for i in range(len(shapes))}
    roots = []
    for i, pidx in enumerate(parents):
        if pidx is None:
            roots.append(i)
        else:
            children[pidx].append(i)

    result = []
    for root in roots:
        outer = shapes[root]
        hole_coords = []
        stack = children[root][:]
        while stack:
            ci = stack.pop()
            hole_coords.append(list(shapes[ci].exterior.coords))
            stack.extend(children.get(ci, []))
        try:
            poly = ShapelyPolygon(outer.exterior.coords, holes=hole_coords) if hole_coords else outer
            if not poly.is_valid:
                poly = poly.buffer(0)
            if not poly.is_empty:
                result.append(poly)
        except Exception:
            # fallback: subtract holes
            try:
                poly_minus = outer
                for h in hole_coords:
                    poly_minus = poly_minus.difference(ShapelyPolygon(h))
                if not poly_minus.is_empty:
                    if poly_minus.geom_type == 'Polygon':
                        result.append(poly_minus)
                    else:
                        for g in poly_minus.geoms:
                            result.append(g)
            except Exception:
                continue

    return result


# ...existing code...
def build_polygons_with_holes(polygons, tolerance=1e-6, hole_area_ratio_threshold=0.001, plot=True):
    """
    Build Shapely Polygons from plain polygons, grouping outer shells with interior holes.

    Behavior:
     - Uses containment to build parent/child relationships.
     - For each outer root, descendants at odd relative depth are potential holes.
     - A descendant becomes an actual hole only if its area >= root.area * hole_area_ratio_threshold.
       Small interior features (e.g. text glyphs) are kept as separate polygons instead of holes.
    Args:
      polygons: list of point-lists
      tolerance: buffer tolerance for containment checks
      hole_area_ratio_threshold: min child/parent area ratio to be treated as a hole
      plot: if True plot outer+holes with the same color
    Returns:
      list of Shapely Polygon objects
    """
    from shapely.geometry import Polygon as ShapelyPolygon
    from shapely.ops import unary_union
    from math import fabs

    shapes = []
    for pts in polygons:
        if not pts or len(pts) < 3:
            continue
        coords = list(pts[:])
        if coords[0] == coords[-1]:
            coords = coords[:-1]
        try:
            p = ShapelyPolygon(coords)
            if not p.is_valid:
                p = p.buffer(0)
            if p.is_empty:
                continue
            shapes.append(p)
        except Exception:
            continue

    if not shapes:
        return []

    # sort by area ascending (smallest first)
    shapes = sorted(shapes, key=lambda s: fabs(s.area))
    n = len(shapes)

    # buffered parents for tolerant containment
    buf = tolerance if tolerance and tolerance > 0 else 0.0
    buffered = [s.buffer(buf) if buf > 0 else s for s in shapes]

    # find smallest parent for each shape (parent index > i because shapes sorted ascending)
    parents = [None] * n
    for i in range(n):
        for j in range(i + 1, n):
            try:
                if buffered[j].contains(shapes[i]):
                    parents[i] = j
                    break
            except Exception:
                continue

    # compute root and relative depth for each shape
    root_of = [None] * n
    rel_depth = [0] * n
    for i in range(n):
        cur = i
        depth = 0
        while parents[cur] is not None:
            cur = parents[cur]
            depth += 1
        root_of[i] = cur
        rel_depth[i] = depth

    # collect indices per root
    roots = {}
    for i in range(n):
        r = root_of[i]
        roots.setdefault(r, []).append(i)

    result = []
    used_as_hole = set()

    # build polygons: for each root, attach qualifying odd-depth descendants as holes
    for r_idx, members in roots.items():
        outer = shapes[r_idx]
        hole_coords = []
        for idx in members:
            if idx == r_idx:
                continue
            # relative depth from root:
            depth = rel_depth[idx]
            if depth % 2 == 1:
                # candidate hole: require minimum area ratio to avoid treating small glyphs as holes
                try:
                    if shapes[idx].area >= max(0.0, outer.area * float(hole_area_ratio_threshold)):
                        hole_coords.append(list(shapes[idx].exterior.coords))
                        used_as_hole.add(idx)
                except Exception:
                    continue

        try:
            poly = ShapelyPolygon(outer.exterior.coords, holes=hole_coords) if hole_coords else outer
            if not poly.is_valid:
                poly = poly.buffer(0)
            if not poly.is_empty:
                result.append(poly)
        except Exception:
            # fallback: subtract holes
            try:
                poly_minus = outer
                for h in hole_coords:
                    poly_minus = poly_minus.difference(ShapelyPolygon(h))
                if not poly_minus.is_empty:
                    if poly_minus.geom_type == 'Polygon':
                        result.append(poly_minus)
                    else:
                        for g in poly_minus.geoms:
                            result.append(g)
            except Exception:
                continue

    # any shapes not used as holes and not roots should be added as standalone polygons
    for i in range(n):
        if i in used_as_hole:
            continue
        if root_of[i] == i:
            # already added as root
            continue
        # add as independent polygon (keeps small features like text)
        try:
            poly = shapes[i]
            if not poly.is_empty:
                result.append(poly)
        except Exception:
            continue

    # plotting (outer + holes share same color)
    if plot and result:
        try:
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(figsize=(8, 8))
            ax.set_aspect('equal', 'box')
            cmap = plt.get_cmap('tab20')
            for k, poly in enumerate(result):
                color = cmap(k % 20)
                x, y = poly.exterior.xy
                ax.plot(x, y, color=color, linewidth=1.2)
                ax.fill(x, y, facecolor=color, alpha=0.4, zorder=0)
                for interior in poly.interiors:
                    ix, iy = interior.xy
                    ax.plot(ix, iy, color=color, linewidth=1.2)
                    ax.fill(ix, iy, facecolor='white', zorder=1)
            ax.autoscale_view()
            plt.show()
        except Exception:
            pass

    return result
# ...existing code...


# ...existing code...
from copy import deepcopy
import math
from shapely.geometry import Polygon as ShapelyPolygon, MultiPolygon
import matplotlib.pyplot as plt
import random
# ...existing code...

# ...existing code...
def shrink_exteriors_simple(polys, beamDiameter, plot=False):
    """
    Very simple shrink: for each Shapely Polygon in `polys` perform poly.buffer(-beamDiameter)
    (no binary search, no heuristics). Plot originals (colored) and shrunk exteriors (black).
    Returns list of resulting Shapely geometries (Polygon or None if collapse/failed).
    """
    from shapely.geometry import Polygon as ShapelyPolygon, MultiPolygon
    import matplotlib.pyplot as plt

    if not polys:
        return []

    results = []
    for poly in polys:
        try:
            if poly is None or poly.is_empty:
                results.append(None)
                continue
            # ensure valid
            if not getattr(poly, "is_valid", True):
                poly = poly.buffer(0)
            shr = poly.buffer(-beamDiameter/2)
            if shr is None or shr.is_empty:
                results.append(None)
                continue
            # if multipolygon choose largest part
            if isinstance(shr, MultiPolygon):
                shr = max(shr.geoms, key=lambda g: g.area)
            results.append(shr)
        except Exception:
            results.append(None)

    # plot originals + shrunk overlay
    if(plot):
        fig, ax = plt.subplots(figsize=(8, 8))
        ax.set_aspect('equal', 'box')
        cmap = plt.get_cmap('tab20')
        # originals colored
        for i, poly in enumerate(polys):
            color = cmap(i % 20)
            if poly is None or getattr(poly, "is_empty", True):
                continue
            parts = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
            for part in parts:
                if not hasattr(part, "exterior"):
                    continue
                x, y = part.exterior.xy
                ax.fill(x, y, facecolor=color, alpha=0.35, edgecolor=color)
                ax.plot(x, y, color=color, linewidth=1.0)
                for interior in part.interiors:
                    ix, iy = interior.xy
                    ax.fill(ix, iy, facecolor='white')
                    ax.plot(ix, iy, color=color, linewidth=1.0)
        # shrunk overlay (black)
        for shr in results:
            if shr is None or getattr(shr, "is_empty", True):
                continue
            parts = list(shr.geoms) if isinstance(shr, MultiPolygon) else [shr]
            for part in parts:
                if not hasattr(part, "exterior"):
                    continue
                sx, sy = part.exterior.xy
                ax.plot(sx, sy, color='black', linewidth=2.0)
                for interior in part.interiors:
                    ix, iy = interior.xy
                    ax.plot(ix, iy, color='black', linewidth=2.0)
        ax.autoscale_view()
        plt.show()

    return results
# ...existing code...


def scale_polygons_coords(polygons, scale=1000.0):
    """
    Simple in-place-style mapper: multiply all polygon coordinates by `scale`.
    Expects `polygons` as a list of polygons where each polygon is an iterable of (x,y) pairs.
    Returns a new list with scaled coordinate lists.
    """
    if not polygons:
        return []
    scaled = []
    for poly in polygons:
        if not poly:
            scaled.append(poly)
            continue
        try:
            scaled_poly = [(float(x) * scale, float(y) * scale) for (x, y) in poly]
            scaled.append(scaled_poly)
        except Exception:
            # if format unexpected, keep original to avoid data loss
            scaled.append(poly)
    return scaled



import re
import matplotlib.pyplot as plt

def _parse_xy(line):
    # find numeric tokens (integers or floats, with optional sign)
    nums = re.findall(r'[-+]?\d*\.\d+|[-+]?\d+', line)
    if len(nums) >= 2:
        return float(nums[0]), float(nums[1])
    return None

def plot_laser_path(filename, show_markers=True, marker_size=4):
    """
    Read file and plot path:
      - first numeric value on a data line => X
      - second numeric value => Y
      - segments between LASER_ON .. LASER_OFF -> red
      - other segments -> gray
    """
    segments = []  # list of tuples (mode, [(x,y), ...]) mode is 'ON' or 'OFF'
    current_mode = 'OFF'
    current_points = []

    with open(filename, 'r') as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue

            # Comments / headers start with '#': treat as boundary between curves
            if line.startswith('#'):
                if current_points:
                    segments.append((current_mode, current_points))
                    current_points = []
                continue

            if line == 'LASER_ON':
                # finish the current OFF segment and start a new ON segment
                if current_points:
                    segments.append((current_mode, current_points))
                current_mode = 'ON'
                current_points = []
                continue

            if line == 'LASER_OFF':
                if current_points:
                    segments.append((current_mode, current_points))
                current_mode = 'OFF'
                current_points = []
                continue

            # otherwise try parse as coordinate line
            pt = _parse_xy(line)
            if pt is not None:
                current_points.append(pt)
            # else ignore non-coordinate lines

    # flush last
    if current_points:
        segments.append((current_mode, current_points))

    # Plot
    fig, ax = plt.subplots()
    for mode, pts in segments:
        if not pts:
            continue
        xs, ys = zip(*pts)
        color = 'red' if mode == 'ON' else 'black'
        ax.plot(xs, ys, color=color, linewidth=1)
        if show_markers:
            ax.scatter(xs, ys, c=color, s=marker_size)

    ax.set_aspect('equal', adjustable='datalim')
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_title(f'Laser path: {filename}')
    # create simple legend
    ax.plot([], [], color='red', label='LASER_ON')
    ax.plot([], [], color='black', label='LASER_OFF')
    ax.legend()
    plt.show()


# ...existing code...
import math

def reducePoints(step, polygons):
    """
    Simple fast reducer using an auxiliary array.

    - step: minimum Euclidean distance to keep a point
    - polygons: iterable of polygons where each polygon is either:
        * a plain list/tuple of (x,y) pairs, or
        * a Shapely Polygon (function will use polygon.exterior.coords)
    Returns a list of reduced polygons as lists of (x,y) tuples (closed: first==last).
    Behavior:
      - always keep a point if it shares exactly the same X or Y with the last kept point
      - otherwise keep the point only if distance(last_kept, point) >= step
      - if reduction collapses a polygon (fewer than 4 points) the original polygon coords are returned
    """
    if not polygons:
        return []

    step = float(step)
    step2 = step * step
    out = []

    for poly in polygons:
        try:
            # get coords (support Shapely Polygon or plain list)
            if hasattr(poly, "exterior"):
                coords = list(poly.exterior.coords)
            else:
                coords = list(poly)

            if not coords:
                out.append([])
                continue

            def to_pt(p):
                return (float(p[0]), float(p[1]))

            aux = []
            aux.append(to_pt(coords[0]))  # append first point

            for p in coords[1:]:
                pt = to_pt(p)
                last = aux[-1]

                # keep if same X or same Y
                if pt[0] == last[0] or pt[1] == last[1]:
                    aux.append(pt)
                    continue

                dx = pt[0] - last[0]
                dy = pt[1] - last[1]
                if dx*dx + dy*dy >= step2:
                    aux.append(pt)
                # else: skip point

            # ensure closure
            if aux and aux[0] != aux[-1]:
                aux.append(aux[0])

            # fallback if collapsed
            if len(aux) < 4:
                orig = [to_pt(q) for q in coords]
                if orig and orig[0] != orig[-1]:
                    orig.append(orig[0])
                out.append(orig)
            else:
                out.append(aux)

        except Exception:
            # on error keep original best-effort
            try:
                coords = list(poly)
                fallback = [(float(q[0]), float(q[1])) for q in coords]
                if fallback and fallback[0] != fallback[-1]:
                    fallback.append(fallback[0])
                out.append(fallback)
            except Exception:
                out.append([])

    return out
# ...existing code...


from shapely.geometry import Polygon as ShapelyPolygon, MultiPolygon
from shapely.affinity import translate as shapely_translate
import matplotlib.pyplot as plt
import math

def translate_and_get_bounds(polygons, ref_point=(9000.0, 9000.0), plot=True):
    """
    Find the point with largest X (tie -> largest Y), compute dx,dy to ref_point,
    translate all polygons by (dx,dy), plot originals (gray) and translated (red),
    and return: (translated_polygons, dx, dy, minX, minY, maxX, maxY).

    - polygons: iterable of Shapely Polygon/MultiPolygon or plain coord-lists.
    - ref_point: target (x,y) for the chosen point.
    - plot: show matplotlib plot if True.
    """
    if not polygons:
        return [], 0.0, 0.0, None, None, None, None

    maxX = -10000000
    maxY = -10000000
    tolerance = 200

    for poly in polygons:
        if not poly: continue

        for point in poly:
            x = float(point[0])
            y = float(point[1])

            if (maxX+tolerance) < x:
                maxX = x
                maxY = y   

            if maxX == x:
                if (maxY+tolerance) < y:
                    maxY = y
                    maxX =x


    ref_x, ref_y = float(ref_point[0]), float(ref_point[1])
    dx = ref_x - maxX
    dy = ref_y - maxY

    # build translated polygons preserving types
    translated = []
    for poly in polygons:
        if poly is None:
            translated.append(None); continue
        
        else:
            coords = list(poly)
            new_coords = []
            for p in coords:
                x = float(p[0]) + dx; y = float(p[1]) + dy
                new_coords.append((x, y))
            translated.append(new_coords)


    min_x = translated[0][0][0]
    min_y = translated[0][0][1]
    max_x = translated[0][0][0]
    max_y = translated[0][0][1]

    for poly in translated: #need only bunderie, dont care about point
        if not poly: continue

        for point in poly:
            x = float(point[0])
            y = float(point[1])

            if min_x > x:
                min_x = x
            
            if max_x < x:
                max_x = x

            if min_y > y:
                min_y = y
            
            if max_y < y:
                max_y = y               
                


    # plotting originals + translated
    if plot:
        fig, ax = plt.subplots(figsize=(8,8))
        ax.set_aspect('equal', 'box')
        # originals gray
        for poly in polygons:
            pts = list(poly)
            xs, ys = zip(*[(float(p[0]), float(p[1])) for p in pts])
            ax.plot(xs, ys, color='lightgray', linewidth=1)

        # translated red
        for t in translated:
            pts = list(t)
            xs, ys = zip(*[(float(p[0]), float(p[1])) for p in pts])
            ax.plot(xs, ys, color='red', linewidth=1.5)

        ax.set_xlabel('X'); ax.set_ylabel('Y')
        ax.set_title('Translated polygons (red) — originals (gray)')
        ax.autoscale_view()
        plt.show()

        print(f"min_X: {min_x}, min_Y: {min_y}, max_X: {max_x}, max_Y: {max_y}")

    return translated, dx, dy, min_x, min_y, max_x, max_y



def translate_polygons_coords(polygons, dx, dy):
    """
    Translate simple polygons by (dx, dy).

    Input:
      - polygons: list of polygons, each polygon is an iterable of (x,y) pairs
                  (None entries are preserved)
      - dx, dy: translation offsets (numbers)

    Returns:
      - new list of polygons with translated coordinates (each polygon is a list of (x,y) tuples)
    """
    if not polygons:
        return []

    out = []
    for poly in polygons:
        if poly is None:
            out.append(None)
            continue
        try:
            coords = list(poly)
        except Exception:
            out.append(poly)
            continue

        translated = []
        for p in coords:
            try:
                x = float(p[0]) + dx
                y = float(p[1]) + dy
                translated.append((x, y))
            except Exception:
                # keep original point if it can't be converted
                translated.append(p)
        out.append(translated)
    return out



def divide_polygons_into_regions(polys, maxX, maxY, minX, minY, regionSize, plot=False):
    """
    Divide polygons into square regions starting from (maxX, maxY) down to (minX, minY).
    
    Args:
        polys: List of polygons (each polygon is list of (x,y) tuples or Shapely Polygon)
        maxX, maxY: Starting point (top-right corner of first region)
        minX, minY: Ending point (bottom-left boundary)
        regionSize: Size of each square region (width = height = regionSize)
        plot: Whether to visualize the regions and assigned polygons
    
    Returns:
        polyregions: List where polyregions[i] contains polygons/points for region i
        regions_info: List of (region_index, x_min, y_min, x_max, y_max) for each region
    """
    
    if not polys:
        return [], []
    
    # Convert Shapely polygons to coordinate lists if needed
    poly_coords = []
    for poly in polys:
        if hasattr(poly, "exterior"):
            # Shapely Polygon - extract exterior coordinates
            coords = list(poly.exterior.coords)
            if coords and coords[0] != coords[-1]:
                coords.append(coords[0])  # Ensure closed polygon
            poly_coords.append(coords)
        else:
            # Already coordinate list
            poly_coords.append(list(poly))
    
    # Calculate number of regions in X and Y directions
    total_width = maxX - minX
    total_height = maxY - minY
    
    num_regions_x = int(math.ceil(total_width / regionSize))
    num_regions_y = int(math.ceil(total_height / regionSize))
    
    print(f"Dividing area into {num_regions_x} x {num_regions_y} = {num_regions_x * num_regions_y} regions")
    print(f"Total area: {total_width:.2f} x {total_height:.2f}")
    print(f"Region size: {regionSize} x {regionSize}")
    
    # Initialize regions
    polyregions = [[] for _ in range(num_regions_x * num_regions_y)]
    regions_info = []
    
    # Create region boundaries
    for i in range(num_regions_x):
        for j in range(num_regions_y):
            region_index = i * num_regions_y + j
            
            # Calculate region boundaries (starting from top-right)
            x_min = maxX - (i + 1) * regionSize
            x_max = maxX - i * regionSize
            y_min = maxY - (j + 1) * regionSize  
            y_max = maxY - j * regionSize
            
            # Ensure we don't go beyond min boundaries
            x_min = max(x_min, minX)
            y_min = max(y_min, minY)
            
            regions_info.append((region_index, x_min, y_min, x_max, y_max))
    
    # Assign polygons to regions
    for poly_idx, poly in enumerate(poly_coords):
        if not poly:
            continue
            
        # Find bounding box of polygon
        poly_x_coords = [p[0] for p in poly]
        poly_y_coords = [p[1] for p in poly]
        
        poly_min_x = min(poly_x_coords)
        poly_max_x = max(poly_x_coords)
        poly_min_y = min(poly_y_coords)
        poly_max_y = max(poly_y_coords)
        
        # Find which regions this polygon intersects
        intersecting_regions = set()
        
        for region_index, x_min, y_min, x_max, y_max in regions_info:
            # Check if polygon bounding box intersects region
            if (poly_max_x >= x_min and poly_min_x <= x_max and 
                poly_max_y >= y_min and poly_min_y <= y_max):
                intersecting_regions.add(region_index)
        
        # Assign polygon to all intersecting regions
        for region_index in intersecting_regions:
            polyregions[region_index].append(poly)
    
    # Statistics
    poly_counts = [len(region) for region in polyregions]
    empty_regions = sum(1 for count in poly_counts if count == 0)
    
    print(f"\nRegion statistics:")
    print(f"Total polygons: {len(poly_coords)}")
    print(f"Regions with polygons: {len(polyregions) - empty_regions}")
    print(f"Empty regions: {empty_regions}")
    print(f"Max polygons in one region: {max(poly_counts)}")
    print(f"Min polygons in one region: {min(poly_counts)}")
    
    # Visualization
    if plot:
        try:
            import matplotlib.pyplot as plt
            from matplotlib.patches import Rectangle
            
            fig, ax = plt.subplots(figsize=(12, 10))
            ax.set_aspect('equal', 'box')
            
            # Plot region grid
            for region_index, x_min, y_min, x_max, y_max in regions_info:
                # Draw region rectangle
                rect = Rectangle((x_min, y_min), x_max - x_min, y_max - y_min,
                               linewidth=1, edgecolor='blue', facecolor='none', alpha=0.7)
                ax.add_patch(rect)
                
                # Add region number
                center_x = (x_min + x_max) / 2
                center_y = (y_min + y_max) / 2
                ax.text(center_x, center_y, str(region_index), 
                       ha='center', va='center', fontsize=8, color='blue',
                       bbox=dict(boxstyle="round,pad=0.1", facecolor='white', alpha=0.7))
            
            # Plot polygons colored by region assignment
            colors = plt.cm.tab20.colors
            for region_index, region_polys in enumerate(polyregions):
                if not region_polys:
                    continue
                    
                color = colors[region_index % len(colors)]
                
                for poly in region_polys:
                    xs, ys = zip(*poly)
                    ax.plot(xs, ys, color=color, linewidth=2, alpha=0.8)
                    ax.fill(xs, ys, color=color, alpha=0.2)
            
            # Set plot limits
            ax.set_xlim(minX - regionSize * 0.1, maxX + regionSize * 0.1)
            ax.set_ylim(minY - regionSize * 0.1, maxY + regionSize * 0.1)
            
            ax.set_xlabel('X')
            ax.set_ylabel('Y')
            ax.set_title(f'Polygon Regions ({len(polyregions)} regions, {len(poly_coords)} polygons)')
            
            plt.tight_layout()
            plt.show()
            
        except Exception as e:
            print(f"Plotting failed: {e}")
    
    return polyregions, regions_info

# --------------------------
#     INCLUDES
# --------------------------

from src.dxfReader        import getEntityMap, getAllPolygons
from src.removePolygon    import removeEqualPolygons
from src.mergePolygon     import mergePolygons
from src.laserPath        import laserPath
from src.groupPolygons    import groupPolygons
from src.optimizePolygons import optimizePolygons
from src.sendPolygon2file import sendPolygons2File, sendPolygons2FilePCB
from utils.generalUtils   import clearFile
from utils.showLaserPath  import showCurvesLaser
from include.constants    import FAIL, DEFAULT_FILE_STEP, DEFAULT_TOLERANCE, DEFAULT_DENSIFY_STEP


# --------------------------
#      PUBLIC METHODS
# --------------------------

def process_dxf1(dxf_filename, outputfilename, fileStep=0.1, tolerance=0.001, beamDiameter = 10, densifyStep = 0.1, sobrePosition = 0, finalResolution = 10):
    """
    Processes a DXF file to generate optimized laser paths for DLW systems.

    Args:
        dxf_filename: Path to input DXF file
        outputfilename: Path to output G-code file
        fileStep: Step size for polygon point sampling (microns, default: 0.1)
        tolerance: Tolerance for geometric operations (microns, default: 0.001)
        beamDiameter: Laser beam diameter (microns, default: 10)
        densifyStep: Step size for point densification (microns, default: 0.1)
        sobrePosition: Percentage overlap between laser passes (default: 0)
        finalResolution: Minimum distance between final path points (microns, default: 10)
    """
    polygons = []
    polyGroups = []

    #1. get the map of dxf
    msp = getEntityMap(filename=dxf_filename)
    if msp is FAIL: return

    #2. traduce the map to polygons
    polygons = getAllPolygons(msp, fileStep, printPoint=False, plot=False)
    if polygons is FAIL: return

    #3. remove equal polygons
    polygons = removeEqualPolygons(polygons, tolerance, plot=False)
 
    #4. merge polygons with the same width, 
    polygons = mergePolygons(polygons, tolerance, plot=False)  #Photonic

    #5. organize the polygons in groups
    polyGroups = groupPolygons(polygons, tolerance, plot=False) #Photonic

    #6. optimize laser path
    polyGroups = optimizePolygons(polyGroups, laserBeamDiameter=beamDiameter, tolerance=tolerance, plot=False)

    #7. give a offset to all polygons due to the laser spot
    polyGroups = laserPath(polyGroups, beamDiameter, densifyStep, sobrePosition, finalResolution, plot=True)

    #8. clear the output file
    clearFile(outputfilename)

    #9. send the new G-code
    sendPolygons2File(polyGroups, Zheight=162, speed=300, filename="commands.txt")

    #10. Show the actual laser path with beam size
    showCurvesLaser(filename="commands.txt", beamDiameter=beamDiameter)

dxf_filename = "tests/teste9.dxf"
beamDiameter = 10
sobrePosition = 21
finalResolution = 40

process_dxf1(dxf_filename    = dxf_filename, 
             outputfilename  = "commands.txt",  
             fileStep        = DEFAULT_FILE_STEP,
             tolerance       = DEFAULT_TOLERANCE, 
             beamDiameter    = beamDiameter,
             densifyStep     = DEFAULT_DENSIFY_STEP,
             sobrePosition   = sobrePosition,
             finalResolution = finalResolution)




"""
#FOR PCBS

polygons = []
polyGroups = []

#1. get the map of dxf
msp = getEntityMap(filename=dxf_filename)
if msp is FAIL: return

mspEdgeCuts = getEntityMap(filename="tests/edgeCuts.dxf")
if mspEdgeCuts is FAIL: return

#2. traduce the map to polygons
polygons = getAllPolygons(msp, fileStep, printPoint=False, plot=False)
if polygons is FAIL: return


polygonsEdgeCuts = getAllPolygons(mspEdgeCuts, fileStep, printPoint=False, plot=False)
if polygonsEdgeCuts is FAIL: return

polygonsEdgeCuts = scale_polygons_coords(polygonsEdgeCuts, scale=1000.0)
polygonsEdgeCuts, dx, dy, minX, minY, maxX, maxY = translate_and_get_bounds(polygonsEdgeCuts, ref_point=(9000.0, 9000.0), plot=True)

polygons = scale_polygons_coords(polygons)
polygons = translate_polygons_coords(polygons, dx, dy)
polygons = mergePolygonsPCB(polygons, tolerance, plot=False) #PCB
polygons = build_polygons_with_holes(polygons, plot=False)
polygons = shrink_exteriors_simple(polygons, beamDiameter, plot=False)
polygons = reducePoints(step=100, polygons=polygons)

regionSize = 19000  #in microns
divide_polygons_into_regions(polygons, maxX, maxY, minX, minY, regionSize, plot=True)

clearFile("commands.txt")
sendPolygons2FilePCB(polygons, Zheight=780, speed=300, filename="commands.txt")
plot_laser_path("commands.txt", show_markers=True, marker_size=2)
"""
