
################################################################
#             Methods contained in this file
################################################################

"""
polyLaserPath(points, beam_diameter)
singlePassageCenterline(points, width, plot=False)
fillPolygon(poly, beamDiameter, sobrePosition, polyWidth, plot=False, printPoints=False)
offsetPolygon(points, beam, plot=False)
"""

################################################################
#                          INCLUDES
################################################################

import numpy as np
import ctypes

from ctypes import c_float
from shapely.geometry import Polygon, MultiPolygon

from include.constants         import FAIL, NORTHWEST
from utils.laserPathProcessing import smooth_and_densify, removeClosePointsSingleLine, removeClosePointsAndMerge,reorderPolyPoints
from utils.polyAnalysis        import addDeformations, polygonMinWidth, determine_start_direction, polygonWidth
from utils.visualization       import plotSingleLine, plotLaserFilledPoly, printOffsetPoints, plotPolyOffsetVsOriginal, plotPolygons, printPoints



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


def polyLaserPath(points, beam_diameter, densifyStep, sobreposition, finalResolution):
    """
    Generates an offset laser path for a polygon based on beam diameter and geometric constraints.

    Args:
        points: List of (x, y) points defining the polygon
        beam_diameter: Laser beam diameter (microns)
        densifyStep: Step size for point densification
        sobreposition: Percentage overlap between laser passes
        finalResolution: Minimum distance between final path points

    Returns:
        List of (x, y) points for the offset laser path, or FAIL if invalid
    """
    polygon =[]
    tolerance = 20 #in percentage


    if(len(points)>4):

        #plotPolygons([points])
        #points = smooth_and_densify(points, densifyStep)
        #plotPolygons([points])

        poly = addDeformations(points, printPoly=False)

    #width = polygonWidth(poly, tol=0.001, max_iter=300)

    width = polygonMinWidth(poly, plot = False)

    maxWidthTol = ( 1 + (tolerance/100) ) * width
    minWidthTol = ( 1 - (tolerance/100) ) * width

    if( minWidthTol < beam_diameter < maxWidthTol ):
        polygon = singlePassageCenterline(poly, width, densifyStep, plot=False)
        polygon = removeClosePointsSingleLine(polygon, min_dist=finalResolution, plot=False)
        return polygon
    
    elif( maxWidthTol>beam_diameter):
        polygons = fillPolygon(poly=poly, beamDiameter=beam_diameter, sobrePosition=sobreposition, densifyStep=densifyStep, polyWidth=width, plot=False, printPoints=False)
        return  removeClosePointsAndMerge(polygons, min_dist=finalResolution, printPoints = False)

    else:
        polygon = singlePassageCenterline(poly, width/2, densifyStep, plot=False)
        polygon = removeClosePointsSingleLine(polygon, min_dist=finalResolution, plot=False)
        print(f"minimum width allowed: {beam_diameter} um   and the polygon  has a width of {width} um")
        return FAIL





def singlePassageCenterline(points, width, densifyStep, plot=False):
    """
    Generates an optimized centerline path for laser processing.
    
    Args:
        points: Input polygon (Shapely Polygon or coordinate list)
        width: Target path width in microns
        plot: Visualization flag
        densifyStep: Step size for point densification
    
    Returns:
        List of (x,y) tuples representing the centerline path
        or FAIL on error
    
    Process:
        1. Validates and prepares input geometry
        2. Creates offset path using Shapely
        3. Processes points through C-optimized slicing
        4. Applies path optimization and ordering
    """
    if not isinstance(points, Polygon):     # Convert to Shapely Polygon if needed
        poly = Polygon(points)
    else:
        poly = points

    if not poly.is_valid:     # Fix invalid polygons
        poly = poly.buffer(0)


    try:# Attempt offset
        d = width/2 - 0.01 #slighty less the the with to not crash the polygon
        offset_geom = poly.buffer(-d)

    except:
        return FAIL

    if offset_geom.is_empty or not offset_geom.is_valid:
        return FAIL


    if offset_geom.geom_type == 'Polygon':     # Extract outline
        outline = list(offset_geom.exterior.coords)
        outline0 = np.round(outline, 3).tolist() 
        direction = determine_start_direction(outline0)
        outline = reorderPolyPoints(outline0, direction)

    elif offset_geom.geom_type == 'MultiPolygon':
        largest = max(offset_geom.geoms, key=lambda g: g.area)
        outline = list(largest.exterior.coords)
        outline = np.round(outline, 3).tolist() 
    else:
        return FAIL

    singleLine = []

    PointArray = Point * len(outline)
    in_points = PointArray(*(Point(x, y) for x, y in outline))
    out_points = PointArray()

    n_ret = libSlice.sliceSingleLine(
        in_points,
        len(outline),
        c_float(width / 2),
        c_float(densifyStep * 2),
        out_points
    )

    # Convert output back to Python list
    singleLine = [(out_points[i].x, out_points[i].y) for i in range(n_ret)]

    """"
    in alternative can slcice with python, btu is much more slower
    singleHLine = []
    for x, y in outline:
        duplicate = False
        
        for hx, hy in singleHLine:
            if abs(y - hy) < STEPFORSMOOTH*2 and abs(x - hx) < width/2:
                duplicate = True
                break
        
        if not duplicate:
            singleHLine.append((x, y))
    """

    if plot:
        plotSingleLine(original_poly=poly, offset_points=outline, centerline_points=singleLine)

    if singleLine and singleLine[-1][0] < singleLine[0][0]:
        singleLine.reverse()

    return singleLine





def fillPolygon(poly, beamDiameter, sobrePosition, densifyStep, polyWidth, plot=False, printPoints=False):
    """
    Generate offset laser fill paths for a given polygon using beam width and overlap rules.

    This function creates multiple inward offsets (shells) of a polygon until the remaining
    space is too narrow for a full pass. If possible, a final centerline is added in the middle.
    Handles interior holes and supports optional plotting and debugging.

    Args:
        poly (shapely.Polygon): Input polygon to be filled.
        beamDiameter (float): Full beam diameter used for offsetting (in microns).
        sobrePosition (float): Percentage overlap between passes (0–100).
        densifyStep: Step size for point densification
        polyWidth (float): Approximate width of the polygon to be filled.
        plot (bool): If True, displays a plot of the filled polygon paths.
        printPoints (bool): If True, prints detailed coordinates of each path.

    Returns:
        list: A list of laser paths, where each path is a list of (x, y) tuples.
            Returns FAIL if the polygon is too small or an offset fails.
    """
    result = []
    polyResults = []
    shell_paths = []
    hole_paths = []

    beam = beamDiameter * (1 - (sobrePosition / 100))
    width = polyWidth
    original_poly = poly  # freeze the original polygon for plotting

    if polyWidth >= beamDiameter:
        newPolygon = offsetPolygon(poly, beamDiameter)
        if newPolygon == FAIL: 
            return FAIL
        polyResults.append(newPolygon)
        width -= 2 * beamDiameter
    else:
        return FAIL

    centerLineList = FAIL  # make sure it's defined

    while True:
        if 0 < width <= beam:
            centerLineList = singlePassageCenterline(poly, polyWidth, densifyStep, plot=False)
            break
        elif width > beam: 
            newPolygon = offsetPolygon(newPolygon, beam * 2)
            if newPolygon == FAIL:
                return FAIL
            polyResults.append(newPolygon)
            width -= beam * 2
        else:
            break


    for poly in polyResults:
        shell_paths.append(list(poly.exterior.coords))

        if poly.interiors:
            hole_coords = list(poly.interiors[0].coords)
            hole_coords = reorderPolyPoints(hole_coords, direction=NORTHWEST)
            hole_paths.append(hole_coords)

    hole_paths.reverse() # Reverse the hole traversal order to preserve laser continuity

    if (0 < width <= beam) and (centerLineList != FAIL):     # Concatenate shells then reversed holes
        result = shell_paths + [centerLineList] + hole_paths #result = shell_paths + hole_paths

    else:
        result = shell_paths + hole_paths


    if plot:
        plotLaserFilledPoly(original_poly = original_poly, filled_paths = result)

    if printPoints:
        printOffsetPoints(filled_paths = result)

    return result





def offsetPolygon(points, beam, plot=False):
    """
    Shrinks a polygon by half the beam diameter for laser path planning in DLW systems.

    Args:
        points (shapely.Polygon): Input polygon to offset.
        beam (float): Beam diameter (microns).
        plot (bool): If True, plots original and offset polygons.

    Returns:
        shapely.Polygon: Offset polygon or FAIL if invalid.
    """
        
    d = beam / 2.0

    poly = points
    if not isinstance(poly, Polygon):
        raise TypeError("offsetPolygon only accepts a Shapely Polygon")
    
    if not poly.is_valid:
        poly = poly.buffer(0)


    try:
        shell = poly.buffer(-d)

        if shell.is_empty or not shell.is_valid:
            return FAIL

        #Determine which geometry to use if multiple pieces, pick the largest
        if isinstance(shell, MultiPolygon):
            shell = max(shell.geoms, key=lambda g: g.area)
        elif not isinstance(shell, Polygon): #if not a polygon return fail, else will be returned the offset_geom
            return FAIL

        # 2. Offset the single hole outward (shrink it)
        hole_coords = None
        if len(poly.interiors) == 1:
            hole_poly = Polygon(poly.interiors[0])
            hole_buf = hole_poly.buffer(+d)

            if hole_buf.is_empty or not hole_buf.is_valid:
                hole_coords = None  # Discard hole if it collapsed
            elif isinstance(hole_buf, MultiPolygon):
                largest = max(hole_buf.geoms, key=lambda g: g.area)
                hole_coords = largest.exterior.coords
            else:
                hole_coords = hole_buf.exterior.coords

        # 3. Build new polygon with updated shell and (maybe) hole
        if hole_coords:
            offset_geom = Polygon(shell=shell, holes=[hole_coords])
        else:
            offset_geom = shell

    except:
        return FAIL

    if plot:
        plotPolyOffsetVsOriginal(original_poly=poly, offset_poly=offset_geom)

    return offset_geom
