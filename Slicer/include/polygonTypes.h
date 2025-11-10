
/**
 * @file polygon_types.h
 * @brief Core type definitions and macros for polygon processing
 *
 * Contains all shared structures, enums, and constants used across the polygon library.
 * This header should have no dependencies other than standard C libraries.
 */

#ifndef POLYGONTYPES_H
#define POLYGONTYPES_H

// Standard library includes
#include <stdbool.h>  // For bool type
#include <stdlib.h>   // For size_t and memory operations
#include <math.h>     // For fabsf() in geometric calculations
#include <stdio.h>    // For debug printing (optional)
#include <string.h>   // For memcpy

// ======================
// Core Constants/Macros
// ======================

/** @brief Failure status code */
#define FAIL 0

/** @brief Success status code */
#define SUCCESS 1

/** @brief Identifier for first polygon in operations */
#define POLY1 1

/** @brief Identifier for second polygon in operations */
#define POLY2 2

/** @brief Window for slicing*/
#define RECENT_WINDOW 200


// ======================
// Geometric Types
// ======================

/** @brief 2D point with floating-point coordinates */
typedef struct {
    float x; /**< Horizontal coordinate */
    float y; /**< Vertical coordinate */
} Point;

/** @brief Polygon representation */
typedef struct {
    Point* points;     /**< Array of vertices */
    int polyLength;    /**< Number of vertices (excluding closing point) */
} Polygon;

// ======================
// Connection Types
// ======================

/** @brief Types of polygon connections */
typedef enum {
    NO_CONNECTION,     /**< Polygons are separate */
    L_SHAPE_INSIDE,    /**< L-shape with one polygon inside the other */
    L_SHAPE_TOUCH,     /**< L-shape with touching edges */
    MULTI_POINT        /**< Connected at two or more points */
} ConnectionType;

/** @brief Shared point data between polygons */
typedef struct {
    Point points[2];  /**< Coordinates of shared points (max 2) */
    int index[4];     /**< Vertex indices: 
                       *   [0] = 1st point in poly1, 
                       *   [1] = 1st point in poly2,
                       *   [2] = 2nd point in poly1,
                       *   [3] = 2nd point in poly2 */
} SharePoints;

/** @brief Complete connection specification */
typedef struct {
    ConnectionType connType;      /**< Type of connection */
    SharePoints sharedPoints;     /**< Shared geometry data */
    int numbSharedPoints;         /**< Count of shared points (1-2) */
} Connection;


#endif // POLYGON_TYPES_H