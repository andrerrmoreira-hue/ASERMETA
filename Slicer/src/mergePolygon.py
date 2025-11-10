"""
High-Performance Polygon Merging (C Accelerated)

Core operations delegated to C for point-intensive workloads:
- mergePolygons (merge.c)
- pointArray allocation (memory.c) 
- geometric predicates (geometry.c)

Python interface handles memory safety and conversions.
"""


# --------------------------
#     INCLUDES
# --------------------------
from utils.visualization import plotPolygons
from ctypes import Structure, POINTER, c_float, c_int
from shapely.geometry import Point
import ctypes



# --------------------------
#      PUBLIC METHOD
# --------------------------
def mergePolygons(polygons, tolerance=0.001, plot=False):
    """Main interface function"""
    num_polys = len(polygons)
    
    # Allocate memory
    c_input = allocateInput(polygons)
    c_output = allocateOutput(num_polys)  # Worst case: no merging
    
    # Call C function
    num_merged = mergelib.mergePolygons(c_input, num_polys, c_output, c_float(tolerance))
    
    # Convert results
    result = convertResults(num_merged)
    
    # Clean up
    freeInput()
    freeOutput(num_merged)

    if(plot):
        plotPolygons(result)
    
    return result





# --------------------------
#      PRIVATE METHODS
# --------------------------

def allocateInput(polygons):
    """Convert Python polygons to C-compatible Polygon array.
    Returns pre-allocated Polygon* array for C function input."""
    global c_input, input_point_arrays
    
    num_polys = len(polygons)
    c_input = (Polygon * num_polys)()
    input_point_arrays = []
    
    for i, poly in enumerate(polygons):
        # Create Point array for this polygon
        points = (Point * len(poly))()
        for j, (x, y) in enumerate(poly):
            points[j].x = x
            points[j].y = y
        
        # Store reference and assign to Polygon struct
        input_point_arrays.append(points)
        c_input[i].points = points
        c_input[i].polyLength = len(poly)
    
    return c_input



def allocateOutput(max_polygons):
    """Allocate empty Polygon array for C function output.
    Size matches worst-case (no merging)."""

    global c_output
    c_output = (Polygon * max_polygons)()
    return c_output



def convertResults(num_merged):
    """Convert C Polygon array back to Python list format.
    Extracts (x,y) tuples from each valid Polygon in output."""
    global c_output
    result = []
    
    for i in range(num_merged):
        poly = []
        length = c_output[i].polyLength
        if length > 0 and c_output[i].points:
            for j in range(length):
                pt = c_output[i].points[j]
                poly.append((float(pt.x), float(pt.y)))
        result.append(poly)
    
    return result



def freeInput():
    """Release all Python-managed input memory.
    Clears global references to input arrays."""
    global c_input, input_point_arrays
    c_input = None
    input_point_arrays = []


def freeOutput(numPolys):
    """Free C-allocated output memory via lib.freeOutPoints.
    Requires explicit count of merged polygons."""
    global c_output
    if c_output:
        alloclib.freeOutPoints(c_output, numPolys)
    c_output = None




# --------------------------
#      C INTERFACE SETUP
# --------------------------

class Point(Structure):
    _fields_ = [("x", c_float), ("y", c_float)]

class Polygon(Structure):
    _fields_ = [("points", POINTER(Point)), ("polyLength", c_int)]

# Load library
mergelib = ctypes.CDLL('bin/libPolyMainMerge.dll')
alloclib = ctypes.CDLL('bin/libPolyMemoryManagement.dll')




# --------------------------
#   C FUNCTION PROTOYTPES
# --------------------------

mergelib.mergePolygons.argtypes = [
    POINTER(Polygon),  # poly
    c_int,            # numberOfPolygons
    POINTER(Polygon),  # polyOut 
    c_float           # tolerance
]

mergelib.mergePolygons.restype = c_int

alloclib.freeOutPoints.argtypes = [POINTER(Polygon), c_int]
alloclib.freeOutPoints.restype = None
