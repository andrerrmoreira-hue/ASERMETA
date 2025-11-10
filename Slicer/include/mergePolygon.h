/**
 * @file mergePolygon.h
 * @brief Main polygon merging interface
 *
 * Provides the core function for merging connected polygons:
 * - Processes arrays of axis-aligned polygons
 * - Identifies and merges connected geometries
 * - Produces simplified output while preserving topology
 *
 * Key Features:
 * - Non-destructive (preserves input data)
 * - Supports multiple connection types
 * - Tolerance-based geometric comparisons
 * - Handles complex merging scenarios
 *
 * Usage Requirements:
 * - Input polygons must be closed (first == last point)
 * - Output array must be pre-allocated
 * - Caller manages output memory lifecycle
 */

#ifndef MERGEPOLYGON_H
#define MERGEPOLYGON_H

#include "polygonTypes.h"
#include "connection.h"
#include "mergePolyUtils.h"
#include "polygonManipulation.h"

/**
 * Merges connected polygons from an input array into a simplified output array.
 * 
 * @param poly Input array of polygons (will not be modified)
 * @param numberOfPolygons Count of polygons in input array
 * @param polyOut Output array for merged results (must be pre-allocated)
 * @param tolerance Geometric tolerance for connection detection
 *
 * @return void - Results are stored in polyOut or FAIL
 * 
 * Process:
 * 1. Creates protected working copy (polysAux)
 * 2. Nested loop connection detection:
 *    - Outer: Processes each polygon as base
 *    - Inner: Checks subsequent polygons for connections
 * 3. Merges connected pairs in-place
 * 4. Compacts array after each merge
 * 5. Copies final results to output
 */
int mergePolygons(Polygon * poly, int numberOfPolygons, Polygon * polyOut, float tolerance);


#endif