/**
 * @file slice.h
 * @brief Laser Path Generation from Polygons
 *
 * Provides specialized algorithms for converting polygons into optimized laser paths:
 * - Point density reduction for efficient movement
 * - Infill pattern generation for solid areas
 * - Geometric filtering for smooth motion
 */


#ifndef SLICE_H
#define SLICE_H

#include "polygonTypes.h"




/**
 * @brief Creates horizontal laser paths with optimized point density
 * @param polyIn Input polygon vertices
 * @param n_points Vertex count in input polygon
 * @param minDist Minimum allowed horizontal spacing (µm)
 * @param sliceSize Vertical slice thickness (µm)
 * @param polyOut Output path points (pre-allocated)
 * @return Number of points in laser path
 *
 * @operation Processes the polygon in horizontal bands:
 * 1. Divides space into layers of [sliceSize] height
 * 2. Within each layer, removes points closer than [minDist]
 * 3. Preserves contour fidelity while reducing points
 * 
 */
int horizontalSlice(const Point *polyIn, int n_points, float minDist, float sliceSize, Point *polyOut) ;




/**
 * @brief Generates vertical laser paths with controlled point density
 * @param minDist Minimum allowed vertical spacing (µm)
 * @param sliceSize Horizontal slice width (µm)
 * @return Number of points in laser path
 *
 * @operation Processes the polygon in vertical bands:
 * 1. Divides space into columns of [sliceSize] width
 * 2. Within each column, removes points closer than [minDist]
 * 3. Maintains critical vertical features
 */
int verticalSlice(const Point *polyIn, int n_points, float minDist, float sliceSize, Point *polyOut);




/**
 * @brief Combined horizontal+vertical laser path optimization
 * @return Number of points in optimized path
 *
 * @operation Pipeline:
 * 1. Applies horizontalSlice() first
 * 2. Processes result through verticalSlice()
 * 3. Produces bidirectionally optimized path
 */
int sliceSingleLine(const Point *polyIn, int n_points, float minDist, float sliceSize, Point *polyOut);




/**
 * @brief Generates evenly spaced laser path points
 * @param spaceDist Target point spacing (µm)
 * @return Number of points in spaced path
 *
 * @operation Strategy:
 * 1. Starts from first point
 * 2. Sequentially includes points only if ≥[spaceDist] from last kept point
 * 3. Always includes final point to maintain closed loops
 *
 */
int removeClosePointsSingleLine(const Point *polyIn, int n_point, float spaceDist, Point *polyOut);



/**
 * @brief Generates dense infill patterns for area coverage
 * @param beam_diameter Focused beam diameter (µm)
 * @param overlap_percent Overlap between passes (0-100%)
 * @param out_points Pre-allocated output array
 * @return Number of infill points generated
 *
 * @operation Algorithm:
 * 1. Calculates vertical step from beam diameter and overlap
 * 2. For each horizontal scanline:
 *    a. Finds all polygon intersections
 *    b. Sorts intersection points
 *    c. Generates points between every other intersection
 */
int infillHorizontal(const Point *polygon, int n_points, float beam_diameter, float overlap_percent, Point *out_points);

#endif /* SLICE_H */