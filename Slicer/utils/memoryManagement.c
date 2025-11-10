/**
 * @file memoryManagement.c
 * @brief Implementation of polygon memory management utilities
 *
 * Handles low-level memory operations for polygon structures:
 * - Bulk allocation of polygon arrays
 * - Safe deallocation of point buffers
 * - Zero-initialization guarantees
 *
 * Memory Model:
 * - All allocations use system heap
 * - Polygon arrays are always zero-initialized
 * - Point buffers may be jagged (variable lengths)
 *
 * Error Handling:
 * - Failed allocations return NULL
 * - Free functions tolerate NULL inputs
 */


#include "../include/memoryManagement.h"


Polygon* allocatePolygonArray(int count) {
    return (Polygon*)calloc(count, sizeof(Polygon));
}


void freeOutPoints(Polygon* polys, int count) {
    if (!polys) return;
    for (int i = 0; i < count; i++) {
        if (polys[i].points) free(polys[i].points);
    }
}



