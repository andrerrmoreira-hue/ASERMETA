/**
 * @file indexPolyManagement.h
 * @brief Polygon index manipulation utilities
 *
 * Provides functions for managing vertex indices during polygon merging operations.
 * Handles index updates for:
 * - Closing point removal
 * - Vertex order inversion
 * - Polygon rotation
 */

#ifndef INDEXPOLYMANAGEMENT_H
#define INDEXPOLYMANAGEMENT_H

#include "polygonTypes.h"



/**
 * Updates shared point indices when a polygon's closing point is removed.
 * 
 * When removing a duplicate closing point from a polygon, this function adjusts
 * any shared point indices that referenced the last point to instead reference
 * the first point (which has identical coordinates).
 *
 * @param polyLength Original length of the polygon before removal
 * @param sharedPoints Pointer to the SharePoints structure to modify
 * @param polyId Specifies which polygon's indices to update (POLY1 or POLY2)
 * @return SUCCESS if indices were updated, FAIL if invalid parameters
 * 
 * @note The function assumes the polygon is closed (first and last points equal)
 */
int updateSharedPoint_Remove(int polyLength, SharePoints *sharedPoints, int polyId);



/**
 * Inverts shared point indices when a polygon's vertex order is reversed.
 * 
 * @param polyLength Length of the polygon (must be ≥3)
 * @param conn Connection structure containing shared points to update (must not be NO_CONNECTION)
 * @param polyId Specifies which polygon's indices to invert (POLY1 or POLY2)
 * @return SUCCESS if indices were updated, FAIL if:
 *            - Invalid parameters (NULL conn, NO_CONNECTION, invalid polyLength)
 *            - Invalid polyId
 *            - Invalid connection type
 *
 * @note For MULTI_POINT connections, inverts both shared point indices
 * @note For L_SHAPE connections, inverts only the relevant shared point index
 * @note Index inversion formula: new_index = (polyLength - 1) - old_index
 */
int invertIndexSharedPoints(int polyLength, Connection *conn, int polyId);



/**
 * Updates shared point indices after polygon rotation.
 * 
 * @param polyLength Original length of the polygon
 * @param conn Connection structure containing shared points to update
 * @param polyId Specifies which polygon was rotated (POLY1 or POLY2)
 * @param rotatePos Position from which the rotation started
 * @return SUCCESS if indices were updated, FAIL if invalid parameters
 */
int rotateSharedPoints(int polyLength, Connection* conn, int polyId, int rotatePos);



/**
 * Determines if a polygon needs vertex order inversion based on shared point positions
 * 
 * @param commonPoints Structure containing shared point indices
 * @param polyId Specifies which polygon to check (POLY1 or POLY2)
 * @param polyLength Length of the polygon being checked
 * @return true if inversion is needed to properly align shared points, false otherwise
 *
 * @note For POLY2: Inversion needed when:
 *       - Index of first shared point (index[1]) < Index of second shared point (index[3])
 *       - OR first shared point is last vertex AND second is first vertex (wrapped case)
 * @note For POLY1: Inversion needed when:
 *       - Index of first shared point (index[0]) > Index of second shared point (index[2])
 *       - OR first shared point is first vertex AND second shared point is first vertex (wrapped case)
 * @note Ensures proper point ordering for subsequent merge operations
 */
bool _needInversion(SharePoints commonPoints, int polyId, int polyLenght);

#endif