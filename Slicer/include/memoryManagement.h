/**
 * @file memoryManagement.h
 * @brief Memory management utilities for polygon structures
 *
 * Provides core allocation/deallocation functions for:
 * - Arrays of polygon structures
 * - Polygon vertex data buffers
 *
 * @note All allocations are zero-initialized
 * @warning Caller must ensure proper freeing of resources
 */

#ifndef MEMORYMANAGEMENT_H
#define MEMORYMANAGEMENT_H

#include "polygonTypes.h"

/**
 * @brief Allocates an array of polygon structures
 * @param count Number of polygons to allocate
 * @return Pointer to zero-initialized array, or NULL on failure
 *
 * @note Equivalent to calloc(count, sizeof(Polygon))
 * @warning Does NOT allocate points arrays for individual polygons
 */
Polygon* allocatePolygonArray(int count);

/**
 * @brief Releases memory for polygon point arrays
 * @param polys Array of polygons to process
 * @param count Number of polygons in array
 *
 * @note Safely handles NULL inputs
 * @warning Does NOT free the polygon array itself
 */
void freeOutPoints(Polygon* polys, int count);

#endif // MEMORYMANAGEMENT_H