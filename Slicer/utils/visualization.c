/**
 * @file debug.c
 * @brief Implementation of polygon debugging utilities
 * 
 * Provides runtime inspection tools for polygon processing:
 * - Visual dump of polygon vertex data
 * - Connection analysis visualization
 * - Geometric validation helpers
 *
 * Key Features:
 * - Human-readable polygon vertex printing
 * - Detailed connection topology analysis
 * - Tolerance-aware point comparison
 * - Closed-loop detection markers
 *
 * Usage Notes:
 * - All outputs go to stdout
 * - Floating-point values print with 4 decimal precision
 * - Connection visualization shows index mappings
 *
 * @warning These functions are for DEBUGGING ONLY
 */


#include "../include/visualization.h"


void printPolygon(const Polygon* poly, const char* id) {
    if (!poly || !poly->points) {
        printf("Invalid polygon\n");
        return;
    }

    if (id) {
        printf("Polygon %s (%d points):\n", id, poly->polyLength);
    } else {
        printf("Polygon (%d points):\n", poly->polyLength);
    }

    for (int i = 0; i < poly->polyLength; i++) { 
        printf("  [%d] (%.4f, %.4f)\n", i, poly->points[i].x, poly->points[i].y);
    }
    printf("\n");
}



void debugPrintConnection(const Connection* conn){
    // Print connection type
    printf("Connection type: ");
    switch(conn->connType){
        case NO_CONNECTION:    printf("NO_CONNECTION\n"); break;
        case L_SHAPE_INSIDE:   printf("L_SHAPE_INSIDE\n"); break;
        case L_SHAPE_TOUCH:    printf("L_SHAPE_TOUCH\n"); break;
        case MULTI_POINT:      printf("MULTI_POINT\n"); break;
        default:               printf("UNKNOWN\n"); break;
    }
    
    // Print shared points
    printf("Number of shared points: %d\n", conn->numbSharedPoints);
    if(conn->numbSharedPoints > 0) {
        printf("Shared points:\n");
        for(int p = 0; p < conn->numbSharedPoints; p++) {
            printf("  Point %d: (%.2f, %.2f)\n", 
                   p, 
                   conn->sharedPoints.points[p].x,
                   conn->sharedPoints.points[p].y);
        }
        
        // Print indices with simple ASCII arrows
        if(conn->connType != NO_CONNECTION){
            printf("Indices:\n");
            if(conn->numbSharedPoints > 0){
                printf("  poly1[%d] <-> poly2[%d]\n", 
                    conn->sharedPoints.index[0],
                    conn->sharedPoints.index[1]);
 
            }
        
            if(conn->numbSharedPoints > 1) {
                printf("  poly1[%d] <-> poly2[%d]\n", 
                    conn->sharedPoints.index[2],
                    conn->sharedPoints.index[3]);
            }
        }
    }
}