/**
 * @file mergePolygon.c
 * @brief Core polygon merging implementation
 *
 * Implements the main polygon merging algorithm that:
 * - Identifies connected polygons
 * - Merges them according to connection type
 * - Produces simplified output
*/

#include "mergePolygon.h"


int mergePolygons(Polygon * poly, int numberOfPolygons, Polygon * polyOut, float tolerance){
    int currentPoly = 0;
    Connection polyConn;

    Polygon *polysAux;  // create a array of auxiliar polygons to avoid damage the memory of "*poly"
    polysAux = malloc(numberOfPolygons * sizeof(Polygon)); //this only alocates a int (4 bytes) and a point* (8 bytes -> 2 int) for polygon
    if(!polysAux) return FAIL;

    for(int i = 0; i< numberOfPolygons; ++i){
        polysAux[i].points = malloc(poly[i].polyLength * sizeof(Point)); //alocate the points of each polygon
        if(!polysAux[i].points) return FAIL;
        memcpy(polysAux[i].points, poly[i].points, poly[i].polyLength*sizeof(Point)); //copy the points of each polygon to polyAux
        polysAux[i].polyLength = poly[i].polyLength; //copy the lenght of eahc polygon
    }

    for( currentPoly = 0; currentPoly < numberOfPolygons; ++currentPoly){ //current polygon
        for(int i = currentPoly+1; i<numberOfPolygons; ++i){ //see if the current polygon merge any other
            
            polyConn = isConnected(polysAux[currentPoly], polysAux[i], tolerance);

            if( polyConn.connType != NO_CONNECTION){                                                    //if they are connected
                
                if(_mergePolygon(polysAux, polyConn, currentPoly, i, tolerance) == FAIL) return FAIL;  //merge them, in the index of currentPoly

                _deletePolygon(polysAux, i, numberOfPolygons);       //delete the polygon since it was merged
                numberOfPolygons --;                                 //decrement the total number of polygons since was removed
                i --;                                                //all the polygons retreat one position, therefore can't increment the i
            }
        }
    }

    if(_copyMergedResults(polysAux, numberOfPolygons, polyOut) == FAIL) return FAIL;

    for (int i = 0; i < numberOfPolygons; i++) {
        free(polysAux[i].points);
    }
    free(polysAux);

    return numberOfPolygons;
}
