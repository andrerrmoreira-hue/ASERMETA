/**
 * @file polygonManipulation.h
 * @brief Polygon geometry manipulation utilities
 *
 * Provides low-level operations for modifying polygon geometry:
 * - Vertex reordering and rotation
 * - Point inversion and removal
 * - Memory management for polygon arrays
 *
 * @note These are internal utilities used by the merging algorithms
 */

#ifndef POLYGONMANIPULATION_H
#define POLYGONMANIPULATION_H

#include "polygonTypes.h"
#include "indexPolyManagement.h"

/**
 * Deletes a polygon from the array by index.
 * 
 * @param polys            Array of Polygon structs
 * @param index            Index of polygon to delete
 * @param numberOfPolygons Total polygons in array (not modified here)
 */
void _deletePolygon(Polygon* polys, int index, int numberOfPolygons);


/**
 * Reorders a polygon's points to prepare for merging by:
 * 1. Removing the closing duplicate point
 * 2. Inverting point order if needed
 * 3. Rotating to position shared points at start/end
 *
 * @param poly The polygon to reorder (will be modified in-place through pointers)
 * @param commonPoints Struct containing shared points and their precomputed indices
 *                    - points[0]: First shared point
 *                    - points[1]: Second shared point
 *                    - index[]: Precomputed positions of shared points
 *
 * @return SUCCESS (1) if reordered correctly,
 *         FAIL (0) if:
 *            - Polygon is invalid
 *            - Closing point removal fails
 *            - Inversion fails when needed
 *            - Rotation fails
 */
int  _reoderPolygonMultiShared(Polygon* poly, Connection* conn, int polyId);



/**
 * Reorders a polygon with a single shared point by removing its closing point and
 * rotating to position the shared point at the start.
 *
 * @param poly Polygon to reorder (modified in-place through pointer)
 * @param commonPoints Contains the shared point and its index in the polygon
 * @return SUCCESS if reordered correctly, FAIL on error
 */
int  _reorderPolygonSingleShared(Polygon poly, Connection conn, int polyId);



/**
 * Removes the duplicate closing point from a polygon if it exists.
 * 
 * @param poly Pointer to the Polygon structure to modify. The function will:
 *             - Reallocate the points array to remove the last point if it duplicates the first
 *             - Update the polyLength accordingly
 * 
 * @return SUCCESS (1) if the closing point was removed, 
 *         FAIL (0) if:
 *             - The polygon has fewer than 3 points (cannot be a valid closed polygon)
 *             - First and last points differ (not a closed polygon)
 *             - Memory reallocation failed
*/
int  _removeClosingPoint(Polygon *poly, SharePoints * sharedPoints, int polyId);



/**
 * Inverts the order of all points in a polygon while preserving geometry.
 * 
 * @param poly Pointer to the Polygon to invert (must be valid/open)
 * @return SUCCESS if inversion succeeded, FAIL if:
 *         - poly is NULL
 *         - Invalid length (< 2 points)
 *         - Memory allocation failed
 * 
 * @note Behavior:
 *       - Reverses ALL points exactly (first becomes last, etc.)
 *       - Maintains original geometry (just changes point order)
 *       - Example: [A,B,C,D] → [D,C,B,A]
 */
int  _invertPoly(Polygon* poly, Connection* conn, int polyId);



/**
 * Rotates polygon to position first shared point at start and second at end.
 * 
 * @param poly        Pointer to Polygon to rotate (modified in-place)
 * @param commonPoints Contains shared points and their indices
 * @return SUCCESS if rotated correctly, FAIL if:
 *         - Invalid input
 *         - Shared points not found
 *         - Memory error
 * 
 * @note Behavior:
 *       - Rotates until first shared point is at poly->points[0]
 *       - Example: [B,C,A,D] with shared A→firstcomon point, D→second comon point→ [A,D,B,C]
 */
int  _rotatePoly(Polygon* poly, Connection* conn, int polyID);


/**
 * Compares two points with a tolerance margin for floating-point coordinates
 * @param a First point
 * @param b Second point
 * @param tolerance Maximum allowed distance between points to be considered equal
 * @return 1 if points are equal within tolerance, 0 otherwise
 */
int arePointsEqual(Point a, Point b, float tolerance);

#endif