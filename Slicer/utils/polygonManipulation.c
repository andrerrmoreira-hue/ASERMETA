/**
 * @file polygonManipulation.c
 * @brief Implementation of polygon geometry manipulation utilities
 *
 * Contains low-level operations for modifying polygon structures:
 * - Vertex reordering and rotation
 * - Point inversion and removal
 * - Memory management operations
 *
 * @note All functions maintain polygon validity (closed loops, proper winding)
 */


#include "../include/polygonManipulation.h"


void _deletePolygon(Polygon* polys, int index, int numberOfPolygons){
    free(polys[index].points); //free the points of the polygon we want to delete

    for (int j = index; j < numberOfPolygons - 1; j++) { //move the elements to the left
        polys[j] = polys[j + 1];
    }

    polys[numberOfPolygons - 1].points = 0; //clear the last element. I not reallocate, beacause that is unecessary because we have controll of the number
    polys[numberOfPolygons - 1].polyLength = 0; //of polys, and also is to slow
}




int _reoderPolygonMultiShared(Polygon* poly, Connection* conn, int polyId){
    
    if(_removeClosingPoint(poly, &conn->sharedPoints, polyId) == FAIL)
        return FAIL; 

    if(_needInversion(conn->sharedPoints, polyId, poly->polyLength)){ //need inversion
        if( _invertPoly(poly, conn, polyId) == FAIL)
            return FAIL;
    }

    int status = _rotatePoly(poly, conn, polyId);

    return status;
}




int _reorderPolygonSingleShared(Polygon poly, Connection conn, int polyId){
    if(_removeClosingPoint(&poly, &conn.sharedPoints, polyId) == FAIL)
        return FAIL; 

    return _rotatePoly(&poly, &conn, polyId);
}



int _removeClosingPoint(Polygon *poly, SharePoints * sharedPoints, int polyId){
    if (poly->polyLength < 3) return FAIL;  //a close polygon shoud have at least 3 points, two equal one diferent

    Point pStart = poly->points[0];
    Point pEnd   = poly->points[poly->polyLength -1];

    if( arePointsEqual(pStart, pEnd, 0.01) ){ //since it cames from .dxf, the only way to be closed is the first and last point be equal

            // Update shared point indices before removing the point
        if (updateSharedPoint_Remove(poly->polyLength, sharedPoints, polyId) == FAIL) {
            return FAIL;
        }

        Point * temp = realloc( poly->points, (poly->polyLength-1) * sizeof(Point) ); //taking out a element, need realocate the array
        if (!temp) {
            return FAIL;  // Realloc failed
        }

        if(temp){//means the realloc not fail
            poly->points = temp;
            poly->polyLength--;
            return SUCCESS;
        } 
    }
    return 0;
}



int _invertPoly(Polygon* poly, Connection* conn, int polyId){
    if (!poly || poly->polyLength < 2) return FAIL; //check if it is a valid open polygon

    Point* inverted = malloc(poly->polyLength * sizeof(Point)); //alocate temporary the inverted points
    if (!inverted) return FAIL;

    if( invertIndexSharedPoints(poly->polyLength, conn, polyId) == FAIL)
        return FAIL;

    for(int i = 0; i < poly->polyLength; i++) {         //reverse all points
        inverted[i] = poly->points[poly->polyLength-1-i];
    }

    free(poly->points);           //replace the original points
    poly->points = inverted;
    return SUCCESS;
}



int _rotatePoly(Polygon* poly, Connection* conn, int polyID){
    int rotatePos = 0;
    if (!poly || poly->polyLength < 2) return FAIL; //an open poly should at least have 2 points

    if(polyID == POLY1){ //should rotate until the  first comon point be in the first position
        rotatePos = conn->sharedPoints.index[0]; //in poly1 the first common point index in in shareedPoints index 0
    }
    else if(polyID == POLY2){ //should rotate until the first point be in the first position
        rotatePos = conn->sharedPoints.index[1]; //poly2 the first common point index in in shareedPoints index 1
    }
    else{
        return FAIL;
    }

    if (rotatePos < 0 || rotatePos >= poly->polyLength){
        return FAIL; //check if the index is valid
    } 

    if (rotatePos == 0) { //if the first comon point is already in index 0 no rotation need
        return SUCCESS;
    }

    //needs rotation
    Point* rotated = malloc(poly->polyLength * sizeof(Point));
    if (!rotated) return FAIL;   

    // Perform rotation
    int pos = 0;
    // 1. Copy from rotate_pos to end (shared point to end)
    for (int i = rotatePos; i < poly->polyLength; i++) {
        rotated[pos++] = poly->points[i];
    }
    // 2. Copy from start to rotate_pos (beginning to shared point)
    for (int i = 0; i < rotatePos; i++) {
        rotated[pos++] = poly->points[i];
    }

    if( rotateSharedPoints(poly->polyLength, conn, polyID, rotatePos) == FAIL)
        return FAIL;

    free(poly->points);  //replace the original points
    poly->points = rotated;
    return SUCCESS;
}


int arePointsEqual(Point a, Point b, float tolerance) {
    float dx = fabsf(a.x - b.x);
    float dy = fabsf(a.y - b.y);
    return (dx <= tolerance) && (dy <= tolerance);
}
