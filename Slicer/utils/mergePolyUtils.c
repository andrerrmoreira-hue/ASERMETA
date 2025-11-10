/**
 * @file mergePolyUtils.c
 * @brief Implementation of polygon merging utilities
 *
 * Contains the core algorithms for merging connected polygons:
 * - Multi-point connections (shared edges)
 * - L-shaped connections (touching or nested)
 * - Result validation and copying
 *
 * @note All merging operations preserve polygon orientation
 * @warning Caller must ensure valid connection types before merging
 */

#include "../include/mergePolyUtils.h"


int _mergePolygon(Polygon* polys, Connection conn, int poly1Index, int poly2Index, float tolerance) {
    switch(conn.connType) {
        case L_SHAPE_TOUCH:  return _mergePolyLShapeTouch(polys, conn, poly1Index, poly2Index);
        case L_SHAPE_INSIDE: return _mergePolyLShapeInside(polys, conn, poly1Index, poly2Index, tolerance);
        case MULTI_POINT:    return _mergePolyMultiPoint(polys, conn, poly1Index, poly2Index);
        default:             return FAIL;
    }
}



int _mergePolyMultiPoint(Polygon* polys, Connection conn, int poly1Index, int poly2Index) {

    // Validate inputs
    if (!polys || conn.numbSharedPoints < 2) return FAIL;


    //reoder the polygons
    if (_reoderPolygonMultiShared(&polys[poly2Index], &conn, POLY2) == FAIL) return FAIL;
    if (_reoderPolygonMultiShared(&polys[poly1Index], &conn, POLY1) == FAIL) return FAIL;

    //update the poly lenght and create a merged polygon
    int poly1Length = polys[poly1Index].polyLength ;
    int poly2Length = polys[poly2Index].polyLength;
    int poly1PointsToCopy = poly1Length - conn.numbSharedPoints;
    int poly2PointsToCopy = poly2Length - conn.numbSharedPoints;

    int mergedPolySize = poly1Length + poly2Length - (conn.numbSharedPoints*2) + 1;
    Point* merged = malloc(mergedPolySize * sizeof(Point));
    if (!merged) return FAIL;


    //put the second polygon without shared points  -> shared points of second poly are always in index 0 and the last
    memcpy(merged,                                                 //start in the first pos of merge
           polys[poly2Index].points + 1,                           //dont append the first point since is a shared point
          (poly2PointsToCopy) * sizeof(Point));                 //dont append the last  point since is a shared point

    //put the first polygon without shared points  -> shared pointss of the first poly are always in index 0 and 1
    memcpy(merged + (poly2PointsToCopy),                       //start the merge in the first empty position after append poly2
           polys[poly1Index].points + 2,                           //skip the shared points
           (poly1PointsToCopy) * sizeof(Point));

    //close the polygon -> add a last element equals to the first
    merged[mergedPolySize - 1] = merged[0];

    // Replace old polygon with merged one
    free(polys[poly1Index].points); 
    polys[poly1Index].points = merged; 
    polys[poly1Index].polyLength = mergedPolySize;

    return SUCCESS;
}



int _mergePolyLShapeTouch(Polygon* polys, Connection conn, int poly1Index, int poly2Index){
    int idx1_p1 = conn.sharedPoints.index[0];

    if( _reorderPolygonSingleShared(polys[poly2Index], conn, POLY2) == FAIL)
        return FAIL;
    
    // Calculate new size
    int mergedPolySize = polys[poly1Index].polyLength + polys[poly2Index].polyLength - 1; //size of the mergedPolygon
    Point* merged = malloc(mergedPolySize * sizeof(Point));
    if (!merged) return FAIL;
    
    // 1. Copy beginning of poly1
    memcpy(merged, polys[poly1Index].points, (idx1_p1) * sizeof(Point));

    // 2. Copy middle section from poly2 
    memcpy(merged + idx1_p1, polys[poly2Index].points, polys[poly2Index].polyLength * sizeof(Point));

    // 3. Copy end of poly1
    memcpy(merged + idx1_p1 + polys[poly2Index].polyLength, polys[poly1Index].points + idx1_p1+1, (polys[poly1Index].polyLength - idx1_p1 - 1) * sizeof(Point));

    free(polys[poly1Index].points);                  // free the old points
    polys[poly1Index].points = merged;               // Then assign new array
    polys[poly1Index].polyLength = mergedPolySize;   // Update the size of polygon

    return SUCCESS;
}



int _mergePolyLShapeInside(Polygon* polys, Connection conn, int poly1Index, int poly2Index, float tolerance) {
    // 1. Remove closing points
    if (_removeClosingPoint(&polys[poly1Index], &conn.sharedPoints, POLY1) == FAIL || 
        _removeClosingPoint(&polys[poly2Index], &conn.sharedPoints, POLY2) == FAIL) {
        return FAIL;
    }

    // 2. Collect all unique points (4 from each poly + 1 shared point)
    const int total_points = 9; // 4+4+1
    Point allPoints[total_points];
    int pos = 0;
    
    // Copy poly1 points
    for (int i = 0; i < polys[poly1Index].polyLength; i++) {
        allPoints[pos++] = polys[poly1Index].points[i];
    }
    
    // Copy poly2 points
    for (int i = 0; i < polys[poly2Index].polyLength; i++) {
        allPoints[pos++] = polys[poly2Index].points[i];
    }
    
    // Add shared point (in case it was removed)
    allPoints[pos] = conn.sharedPoints.points[0];

    // 3. Find key points
    float a = conn.sharedPoints.points[0].x; // Shared x
    float b = conn.sharedPoints.points[0].y; // Shared y
    float c = 0, d=0, e=0, f=0;
    float max_x_dist = 0;
    float max_y_dist = 0;

    // Find c (farthest x at y=b) and f (farthest y at x=a)
    for (int i = 0; i < total_points; i++) {
        if (fabs(allPoints[i].y - b) < tolerance) {
            float dist = fabs(a - allPoints[i].x);
            if (dist > max_x_dist) {
                c = allPoints[i].x;
                max_x_dist = dist;
            }
        }
        
        if (fabs(allPoints[i].x - a) < tolerance) {
            float dist = fabs(b - allPoints[i].y);
            if (dist > max_y_dist) {
                f = allPoints[i].y;
                max_y_dist = dist;
            }
        }
    }

    // Find d (y at x=c) and e (x at y=f)
    for (int i = 0; i < total_points; i++) {
        if (fabs(allPoints[i].x - c) < tolerance && 
            fabs(allPoints[i].y - b) > tolerance) {
            d = allPoints[i].y;
        }
        
        if (fabs(allPoints[i].y - f) < tolerance && 
            fabs(allPoints[i].x - a) > tolerance) {
            e = allPoints[i].x;
        }
    }

    // 4. Create merged polygon (6 points)
    Point* merged = malloc(6 * sizeof(Point));
    if (!merged) return FAIL;

    merged[0] = (Point){a, b}; // [a,b]
    merged[1] = (Point){c, b}; // [c,b] 
    merged[2] = (Point){c, d}; // [c,d]
    merged[3] = (Point){e, d}; // [e,d]
    merged[4] = (Point){e, f}; // [e,f]
    merged[5] = (Point){a, f}; // [a,f]

    // 5. Update polygon
    free(polys[poly1Index].points);
    polys[poly1Index].points = merged;
    polys[poly1Index].polyLength = 6;
    return SUCCESS;
}



int _copyMergedResults(Polygon *polysAux, int numberOfPolygons, Polygon *polyOut) {
    for (int i = 0; i < numberOfPolygons; i++) {
        polyOut[i].points = malloc(polysAux[i].polyLength * sizeof(Point));
        if(!polyOut[i].points) return FAIL;

        memcpy(polyOut[i].points, polysAux[i].points, polysAux[i].polyLength * sizeof(Point));
        polyOut[i].polyLength = polysAux[i].polyLength;
    }
    return SUCCESS;
}
