"""
DXF to Laser Path Processing Module

Converts DXF files to optimized laser paths for Direct Laser Writing (DLW) systems.
Handles polygon extraction, deduplication, merging, grouping, optimization, and G-code generation.

Key Functions:
- process_dxf1: Main function for processing DXF files to laser paths
"""


# --------------------------
#     INCLUDES
# --------------------------
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.dxfReader        import getEntityMap, getAllPolygons
from src.removePolygon    import removeEqualPolygons
from src.mergePolygon     import mergePolygons
from src.laserPath        import laserPath
from src.groupPolygons    import groupPolygons
from src.optimizePolygons import optimizePolygons
from src.sendPolygon2file import sendPolygons2File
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

    Returns:
        None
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
    polygons = mergePolygons(polygons, tolerance, plot=True)

    #5. organize the polygons in groups
    polyGroups = groupPolygons(polygons, tolerance, plot=False)

    #6. optimize laser path
    polyGroups = optimizePolygons(polyGroups, laserBeamDiameter=beamDiameter, tolerance=tolerance, plot=False)

    #7. give a offset to all polygons due to the laser spot
    polyGroups = laserPath(polyGroups, beamDiameter, densifyStep, sobrePosition, finalResolution, plot=True)

    #8. clear the output file
    clearFile(outputfilename)

    #9. send the new G-code
    sendPolygons2File(polyGroups, Zheight=780, speed=300, filename=outputfilename)

    #10. Show the actual laser path with beam size
    #showCurvesLaser(filename="commands.txt", beamDiameter=beamDiameter)

dxf_filename = "tests/ArchV4.dxf"
beamDiameter = 10
sobrePosition = 0
finalResolution = 40

process_dxf1(dxf_filename    = dxf_filename, 
             outputfilename  = "commands.txt",  
             fileStep        = DEFAULT_FILE_STEP,
             tolerance       = DEFAULT_TOLERANCE, 
             beamDiameter    = beamDiameter,
             densifyStep     = DEFAULT_DENSIFY_STEP,
             sobrePosition   = sobrePosition,
             finalResolution = finalResolution)
