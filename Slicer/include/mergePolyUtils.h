/**
 * @file mergePolyUtils.h
 * @brief Polygon merging utilities
 *
 * Contains internal functions for merging connected polygons of various types:
 * - Multi-point connections (shared edges)
 * - L-shaped connections (touching or nested)
 * - Result validation and copying
 *
 * @note These are internal utilities used by mergePolygons()
 */

#ifndef MERGEPOLYUTILS_H
#define MERGEPOLYUTILS_H

#include "polygonTypes.h"
#include "polygonManipulation.h"


/**
 * Merges two connected polygons and ensures the result is properly closed.
 * 
 * @param polys Array of polygons (poly1 will contain merged result)
 * @param conn Connection data between polygons
 * @param poly1Index Index of primary polygon (will be modified)
 * @param poly2Index Index of secondary polygon (will be deleted after merge)
 * @param tolerance Geometric tolerance for merging
 * @return SUCCESS if merged and closed properly, FAIL otherwise
 */
int _mergePolygon(Polygon* polys, Connection conn, int poly1Index, int poly2Index, float tolerance);



/**
 * Merges two connected polygons into poly1 using precomputed shared-point indices.
 * 
 * @param polys         Array of polygons (poly1 will be modified)
 * @param conn          Connection data containing shared points and their indices
 * @param poly1Index    Index of the first polygon (will contain merged result)
 * @param poly2Index    Index of the second polygon (unchanged)
 * @param tolerance     Unused parameter (kept for future compatibility)
 * 
 * @return              SUCCESS (1) on successful merge, 
 *                      FAIL (0) on memory allocation error
 */
int _mergePolyMultiPoint(Polygon* polys, Connection conn, int poly1Index, int poly2Index);



/**
 * Merges two L-shaped polygons connected at a single vertex.
 * 
 *        poly2
 *        ---------
 * poly1  |       |
 * .......|       | 
 * :     :|       |
 * .......o--------  ← Shared vertex ('o')
 * 
 * @param polys Array of polygons where:
 *              - polys[poly1Index] will contain merged result
 *              - polys[poly2Index] remains unchanged
 * @param conn Connection data containing:
 *             - sharedPoints.points[0]: The single shared vertex
 *             - index[0]: Position of shared point in poly1
 *             - index[1]: Position of shared point in poly2
 * @param poly1Index Index of base polygon (horizontal in diagram)
 * @param poly2Index Index of attached polygon (vertical in diagram)
 * @param tolerance Unused (kept for interface consistency)
 * 
 * @return SUCCESS (1) if merged successfully, FAIL (0) if:
 *         - Memory allocation fails
 *         - Invalid indices provided
 *         - Reordering poly2 fails
 */
int _mergePolyLShapeTouch(Polygon* polys, Connection conn, int poly1Index, int poly2Index);



/**
 * Merges two L-shaped polygons where one is nested inside the other.
 * 
 * @param polys Array of polygons (poly1 will contain merged result)
 * @param conn Connection data with shared points
 * @param poly1Index Index of outer polygon
 * @param poly2Index Index of inner polygon 
 * @param tolerance Geometric tolerance for point matching
 * @return SUCCESS if merged, FAIL on error
 */
int _mergePolyLShapeInside(Polygon* polys, Connection conn, int poly1Index, int poly2Index, float tolerance);



/**
 * Copies merged polygons from working array to output.
 * 
 * @param polysAux Working array containing merged polygons
 * @param numberOfPolygons Current count of remaining polygons
 * @param polyOut Pre-allocated output array
 * @return SUCCESS (1) if merged, FAIL (0) on error
 */
int _copyMergedResults(Polygon *polysAux, int numberOfPolygons, Polygon *polyOut);

#endif