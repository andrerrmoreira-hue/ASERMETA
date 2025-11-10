/**
 * @file debug.h
 * @brief Debugging utilities for polygon processing
 *
 * Provides visualization tools for inspecting:
 * - Polygon vertex data
 * - Connection states between polygons
 * 
 * @note These are development tools and should be excluded from production builds
 */

#ifndef VISUALIZATION_H
#define VISUALIZATION_H


#include "polygonTypes.h"

/**
 * @brief Prints a polygon's vertex data to stdout
 * @param poly Polygon to display (must be valid)
 * @param id Optional identifier string (can be NULL)
 * 
 * @note Output format:
 *       Polygon [ID] (N points):
 *         [0] (x.xx, y.yy)
 *         [1] (x.xx, y.yy)
 *         ... (last point repeats first if closed)
 */
void printPolygon(const Polygon* poly, const char* id);



/**
 * @brief Prints connection analysis results
 * @param conn Connection to analyze (must be valid)
 * 
 * @note Output includes:
 *       - Connection type (L-shape, multi-point, etc.)
 *       - Shared point coordinates
 *       - Vertex indices of shared points
 *       - Visualization of connection topology
 */
void debugPrintConnection(const Connection* conn);

#endif