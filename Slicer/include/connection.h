/**
 * @file connection.h
 * @brief Polygon connection detection module
 * 
 * Provides geometric analysis utilities to determine how two axis-aligned polygons 
 * are connected. Used as a core component by mergePolygons().
 *
 * Key functionalities:
 * - Detect shared vertices/edges between polygons
 * - Classify connection types (L-shape, multi-point, etc.)
 * - Geometric comparisons with tolerance
 */

#ifndef CONNECTION_H
#define CONNECTION_H

#include "polygonTypes.h"
#include "polygonManipulation.h"

/**
 * Detects connection type between two axis-aligned polygons.
 * 
 * @param poly1 First polygon (input, unmodified)
 * @param poly2 Second polygon (input, unmodified)
 * @param tolerance Max distance to consider points equal
 * 
 * @return Connection struct with:
 *         - connType: NO_CONNECTION/MULTI_POINT/L_SHAPE_INSIDE/L_SHAPE_TOUCH
 *         - sharedPoints: Array of 1-2 shared points
 *         - index[4]: Indices [poly1_p1, poly2_p1, poly1_p2, poly2_p2]
 *         - numbSharedPoints: Count of shared points (0-2)
 */
Connection isConnected(Polygon poly1, Polygon poly2, float tolerance);



/**
 * Checks if a point lies on any edge of an axis-aligned polygon.
 * 
 * @param p The point to test (Point struct with x/y coordinates)
 * @param poly The polygon to check against (must be axis-aligned)
 * @param tolerance Maximum allowed distance to consider point on edge
 * 
 * @return true if:
 *         - Point lies on any vertical/horizontal edge of the polygon
 *         - Within tolerance distance of the edge
 *         false otherwise
 */
bool isPointInsidePolygon(Point p, Polygon poly, float tolerance);


#endif