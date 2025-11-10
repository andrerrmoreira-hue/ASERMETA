/**
 * @file connection.c
 * @brief Implementation of polygon connection detection
 *
 * Implements the geometric algorithms declared in connection.h.
 * All functions are designed to work with axis-aligned rectangles.
 *
 * @note Tolerance-based comparisons are used throughout to handle 
 * floating-point precision issues in geometric calculations.
 */

#include "../include/connection.h"


Connection isConnected(Polygon poly1, Polygon poly2, float tolerance){
    Connection conn = {0};
    Polygon tmp1    = {0};
    Polygon tmp2    = {0};
    int numPoints   =  0;


    //fill connection
    conn.connType = NO_CONNECTION;
    conn.numbSharedPoints = 0;
    for (int i = 0; i < 4; i++) conn.sharedPoints.index[i] = -1;


    //create tmp1 and tmp2 to not damage poly1 and poly2 (memory problems)
    tmp1.polyLength = poly1.polyLength;
    tmp1.points = malloc(poly1.polyLength * sizeof(Point));
    if (!tmp1.points) return conn;
    memcpy(tmp1.points, poly1.points, poly1.polyLength * sizeof(Point));

    tmp2.polyLength = poly2.polyLength;
    tmp2.points = malloc(poly2.polyLength * sizeof(Point));
    if (!tmp2.points){
        free(tmp1.points);
        return conn;
    }
    memcpy(tmp2.points, poly2.points, poly2.polyLength * sizeof(Point));

    _removeClosingPoint(&tmp1, &conn.sharedPoints, POLY1);
    _removeClosingPoint(&tmp2, &conn.sharedPoints, POLY2);

    // Find shared points
    for (int i = 0; i < tmp1.polyLength; i++) {
        for (int j = 0; j < tmp2.polyLength; j++) {
            if (arePointsEqual(tmp1.points[i], tmp2.points[j], tolerance)) {
                if (numPoints < 2) {  // We only care about first 2 shared points
                    conn.sharedPoints.points[numPoints] = tmp1.points[i];
                    conn.sharedPoints.index[2*numPoints] = i;   // poly1 index
                    conn.sharedPoints.index[2*numPoints+1] = j; // poly2 index
                    numPoints++;
                }
            }
        }
    }

    conn.numbSharedPoints = numPoints;

    if (numPoints >= 3) {
        conn.connType = NO_CONNECTION;
    } 
    else if (numPoints == 2) {
        conn.connType = MULTI_POINT;
    } 

    else if (numPoints == 1){
        // L-shape detection
        int is_contained = 0;
        Point shared = conn.sharedPoints.points[0];

        // Check if any point of poly1 is inside poly2's boundaries
        for (int i = 0; i < tmp1.polyLength; i++) {
            if (isPointInsidePolygon(tmp1.points[i], tmp2, tolerance) && !arePointsEqual(tmp1.points[i], shared, tolerance)) {
                is_contained = 1;
                break;
            }
        }
        conn.connType = is_contained ? L_SHAPE_INSIDE : L_SHAPE_TOUCH;
    }

    //debugPrintConnection(&conn);

    free(tmp1.points);
    free(tmp2.points);
    return conn;
}




bool isPointInsidePolygon(Point p, Polygon poly, float tolerance) {
    // Check each edge segment
    for (int i = 1; i < poly.polyLength; i++) {
        Point p1 = poly.points[i-1];
        Point p2 = poly.points[i];

        // Vertical edge check (same X)
        if (fabs(p1.x - p2.x) < tolerance && 
            fabs(p.x - p1.x) < tolerance) {
            
            float y_min = fminf(p1.y, p2.y);
            float y_max = fmaxf(p1.y, p2.y);
            
            if (p.y >= y_min - tolerance && p.y <= y_max + tolerance) {
                return true;
            }
        }
        
        // Horizontal edge check (same Y)
        if (fabs(p1.y - p2.y) < tolerance && 
            fabs(p.y - p1.y) < tolerance) {
            
            float x_min = fminf(p1.x, p2.x);
            float x_max = fmaxf(p1.x, p2.x);
            
            if (p.x >= x_min - tolerance && p.x <= x_max + tolerance) {
                return true;
            }
        }
    }
    
    // Check last-to-first edge
    Point p1 = poly.points[poly.polyLength-1];
    Point p2 = poly.points[0];
    
    // Vertical edge
    if (fabs(p1.x - p2.x) < tolerance && 
        fabs(p.x - p1.x) < tolerance) {
        
        float y_min = fminf(p1.y, p2.y);
        float y_max = fmaxf(p1.y, p2.y);
        
        if (p.y >= y_min - tolerance && p.y <= y_max + tolerance) {
            return true;
        }
    }
    
    // Horizontal edge
    if (fabs(p1.y - p2.y) < tolerance && 
        fabs(p.y - p1.y) < tolerance) {
        
        float x_min = fminf(p1.x, p2.x);
        float x_max = fmaxf(p1.x, p2.x);
        
        if (p.x >= x_min - tolerance && p.x <= x_max + tolerance) {
            return true;
        }
    }

    return false;
}
