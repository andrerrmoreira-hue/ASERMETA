/**
 * @file indexPolyManagement.c
 * @brief Implementation of polygon index manipulation utilities
 *
 * Handles index transformations during polygon merging operations:
 * - Adjusts indices when closing points are removed
 * - Updates references during vertex order inversion
 * - Maintains consistency during polygon rotation
 *
 */

#include "../include/indexPolyManagement.h"


int updateSharedPoint_Remove(int polyLength, SharePoints *sharedPoints, int polyId) {
    // Validate inputs
    if (!sharedPoints || polyLength < 3) {
        return FAIL;
    }

    if (polyId == POLY1) {
        // Update poly1 indices (0 and 2)
        if (sharedPoints->index[0] == polyLength - 1) {
            sharedPoints->index[0] = 0;
        }
        if (sharedPoints->index[2] == polyLength - 1) {
            sharedPoints->index[2] = 0;
        }
    }
    else if (polyId == POLY2) {
        // Update poly2 indices (1 and 3)
        if (sharedPoints->index[1] == polyLength - 1) {
            sharedPoints->index[1] = 0;
        }
        if (sharedPoints->index[3] == polyLength - 1) {
            sharedPoints->index[3] = 0;
        }
    }
    else {
        return FAIL;  //polyId != POLY1 or POLY2
    }

    return SUCCESS;
}



int invertIndexSharedPoints(int polyLength, Connection *conn, int polyId) {
    // Validate inputs
    if (!conn || conn->connType == NO_CONNECTION || polyLength < 3) {
        return FAIL;
    }

    if (conn->connType == MULTI_POINT) {
        if (polyId == POLY1) {
            // Invert both poly1 indices (0 and 2)
            conn->sharedPoints.index[0] = (polyLength - 1) - conn->sharedPoints.index[0];
            conn->sharedPoints.index[2] = (polyLength - 1) - conn->sharedPoints.index[2];
        }
        else if (polyId == POLY2) {
            // Invert both poly2 indices (1 and 3)
            conn->sharedPoints.index[1] = (polyLength - 1) - conn->sharedPoints.index[1];
            conn->sharedPoints.index[3] = (polyLength - 1) - conn->sharedPoints.index[3];
        }
        else {
            return FAIL;
        }
    }
    else if (conn->connType == L_SHAPE_INSIDE || conn->connType == L_SHAPE_TOUCH) {
        if (polyId == POLY1) {
            // Invert poly1's single shared point (index 0)
            conn->sharedPoints.index[0] = (polyLength - 1) - conn->sharedPoints.index[0];
        }
        else if (polyId == POLY2) {
            // Invert poly2's single shared point (index 1)
            conn->sharedPoints.index[1] = (polyLength - 1) - conn->sharedPoints.index[1];
        }
        else {
            return FAIL;
        }
    }
    else {
        return FAIL;
    }

    return SUCCESS;
}



int rotateSharedPoints(int polyLength, Connection* conn, int polyId, int rotatePos) {
    // Validate inputs
    if (!conn || conn->connType == NO_CONNECTION || polyLength < 3) {
        return FAIL;
    }
    if (rotatePos <= 0 || rotatePos >= polyLength) {
        return FAIL;
    }

    if (conn->connType == MULTI_POINT) {
        if (polyId == POLY1) {
            // Update first poly1 index (0)
            if (conn->sharedPoints.index[0] >= rotatePos) {
                conn->sharedPoints.index[0] -= rotatePos;
            } else {
                conn->sharedPoints.index[0] += polyLength - rotatePos;
            }
            
            // Update second poly1 index (2)
            if (conn->sharedPoints.index[2] >= rotatePos) {
                conn->sharedPoints.index[2] -= rotatePos;
            } else {
                conn->sharedPoints.index[2] += polyLength - rotatePos;
            }
        }
        else if (polyId == POLY2) {
            // Update first poly2 index (1)
            if (conn->sharedPoints.index[1] >= rotatePos) {
                conn->sharedPoints.index[1] -= rotatePos;
            } else {
                conn->sharedPoints.index[1] += polyLength - rotatePos;
            }
            
            // Update second poly2 index (3)
            if (conn->sharedPoints.index[3] >= rotatePos) {
                conn->sharedPoints.index[3] -= rotatePos;
            } else {
                conn->sharedPoints.index[3] += polyLength - rotatePos;
            }
        }
        else {
            return FAIL;
        }
    }
    else if (conn->connType == L_SHAPE_INSIDE || conn->connType == L_SHAPE_TOUCH) {
        if (polyId == POLY1) {
            // Update poly1's single shared point (index 0)
            if (conn->sharedPoints.index[0] >= rotatePos) {
                conn->sharedPoints.index[0] -= rotatePos;
            } else {
                conn->sharedPoints.index[0] += polyLength - rotatePos;
            }
        }
        else if (polyId == POLY2) {
            // Update poly2's single shared point (index 1)
            if (conn->sharedPoints.index[1] >= rotatePos) {
                conn->sharedPoints.index[1] -= rotatePos;
            } else {
                conn->sharedPoints.index[1] += polyLength - rotatePos;
            }
        }
        else {
            return FAIL;
        }
    }
    else {
        return FAIL;
    }

    return SUCCESS;
}



bool _needInversion(SharePoints commonPoints, int polyId, int polyLength) {
    if (polyId == POLY2) {
        if(commonPoints.index[1] == 0 && commonPoints.index[3] == polyLength-1) //means they are already in the correct place
            return false;

        // Poly2 needs inversion if:
        // 1. First shared point comes before second in original order
        // 2. Or they wrap around the polygon boundary
        return (commonPoints.index[1] < commonPoints.index[3]) || 
               (commonPoints.index[1] == polyLength-1 && commonPoints.index[3] == 0);
    }
    else if (polyId == POLY1) {
        // Poly1 needs inversion if:
        // 1. First shared point comes afet second in original order
        // 2. Or they wrap around the polygon boundary
        return (commonPoints.index[0] > commonPoints.index[2]) || 
               (commonPoints.index[2] == polyLength-1 && commonPoints.index[0] == 0);
    }
    return false;
}