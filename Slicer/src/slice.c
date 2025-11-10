/**
 * @file slice.c
 * @brief Polygon slicing and point reduction algorithms
 *
 * Contains implementations for:
 * - Horizontal/Vertical point reduction
 * - Single-line slicing
 * - Close point removal
 * - Horizontal infill pattern generation
 */

#include "slice.h"

int horizontalSlice(const Point  *polyIn, int n_points, float minDist, float sliceSize, Point  *polyOut) {

    int outIndex = 0;
    bool tooclose = false;
    float x, y, hx, hy;

    for(int i = 0; i < n_points; ++i){
        x = polyIn[i].x;
        y = polyIn[i].y;
        tooclose = false;

        for(int j = 0; j < outIndex; ++j){
            hx = polyOut[j].x;
            hy = polyOut[j].y;

            if ( (fabsf(y - hy) < sliceSize) && (fabsf(x - hx) < minDist) ) {
                tooclose = true;
                break;
            }
        }

        if( !tooclose ){
            polyOut[outIndex].x = x;
            polyOut[outIndex].y = y;
            outIndex++;
        }
    }

    return outIndex;
}





int verticalSlice(const Point  *polyIn, int n_points, float minDist, float sliceSize, Point  *polyOut) {

    int outIndex = 0;
    bool tooclose = false;
    float x, y, px, py;

    for(int i = 0; i < n_points; ++i){
        x = polyIn[i].x;
        y = polyIn[i].y;
        tooclose = false;

        for(int j = 0; j < outIndex; ++j){
            px = polyOut[j].x;
            py = polyOut[j].y;

            if (fabsf(x - px) < sliceSize && fabsf(y - py) < minDist) {
                tooclose = true;
                break;
            }
        }

        if( !tooclose ){
            polyOut[outIndex].x = x;
            polyOut[outIndex].y = y;
            outIndex++;
        }
    }

    return outIndex;
}




int sliceSingleLine(const Point  *polyIn, int n_points, float minDist, float sliceSize, Point  *polyOut){
    Point  *polyHSlice;
    int nPointsHSlice = 0;
    int nPointsSliced = 0;

    polyHSlice = (Point *)malloc(n_points * sizeof(Point ));
    if(polyHSlice == NULL){
        printf("Error alocating mememory");
        return -1;
    }
    
    memset(polyHSlice, 0, n_points * sizeof(Point ));

    nPointsHSlice = horizontalSlice(polyIn, n_points, minDist, sliceSize, polyHSlice);

    nPointsSliced = verticalSlice(polyHSlice, nPointsHSlice, minDist, sliceSize, polyOut);

    free(polyHSlice);

    return nPointsSliced;
}





int removeClosePointsSingleLine(const Point *polyIn, int n_point, float spaceDist, Point  *polyOut){
    float lastPyAppended, lastPxAppended, px, py;
    int currentPoint = 1;
    int outIndex = 1;

    //put the first point
    polyOut[0].x = polyIn[0].x;
    polyOut[0].y = polyIn[0].y;
    lastPxAppended = polyOut[0].x;
    lastPyAppended = polyOut[0].y;


    while(currentPoint < n_point){     //each new point, see if it is the distance is greater the spaceDist from the previous point put it in the array
        px = polyIn[currentPoint].x;  //since is just a single horizontal line, connected menas the points are not random organized in the array, therefore
        py = polyIn[currentPoint].y;  //we can just look for the last point appended
       
        if(currentPoint == (n_point - 1)){ //append always the last point, to not resize the poly
            polyOut[outIndex].x = px;
            polyOut[outIndex].y = py;
            outIndex++;
            break;
        }

        if(  sqrt( ((px-lastPxAppended)*(px-lastPxAppended)) + ((py-lastPyAppended)*(py-lastPyAppended)) ) >=  spaceDist ){
            polyOut[outIndex].x = px;
            polyOut[outIndex].y = py;
            outIndex++;
            lastPxAppended = px;
            lastPyAppended = py;
        }

        currentPoint = currentPoint+1;
    }

    return outIndex;
}




int infillHorizontal(const Point  *polygon, int n_points, float beam_diameter, float overlap_percent, Point  *out_points) {
    if (n_points < 3) return 0;

    float stepY = beam_diameter * (1.0f - overlap_percent / 100.0f);
    float stepX = stepY;  // same for uniform point spacing along X

    if (stepY <= 0) return 0;

    // Compute vertical bounds
    float minY = polygon[0].y, maxY = polygon[0].y;
    for (int i = 1; i < n_points; ++i) {
        if (polygon[i].y < minY) minY = polygon[i].y;
        if (polygon[i].y > maxY) maxY = polygon[i].y;
    }

    int outIndex = 0;

    for (float y = maxY; y >= minY; y -= stepY) {
        float x_intersections[256];
        int n_x = 0;

        // Find all intersections with this horizontal line y
        for (int i = 0; i < n_points; ++i) {
            Point  p0 = polygon[i];
            Point  p1 = polygon[(i + 1) % n_points];  // wrap

            // Check for crossing the line y
            if ((p0.y <= y && p1.y >= y) || (p1.y <= y && p0.y >= y)) {
                if (p0.y == p1.y) continue;  // skip horizontal edges
                float t = (y - p0.y) / (p1.y - p0.y);
                float x = p0.x + t * (p1.x - p0.x);
                x_intersections[n_x++] = x;
            }
        }

        // Sort X values
        for (int i = 0; i < n_x - 1; ++i) {
            for (int j = i + 1; j < n_x; ++j) {
                if (x_intersections[i] > x_intersections[j]) {
                    float tmp = x_intersections[i];
                    x_intersections[i] = x_intersections[j];
                    x_intersections[j] = tmp;
                }
            }
        }

        // For each pair of X values, generate points along the line
        for (int i = 0; i + 1 < n_x; i += 2) {
            float x0 = x_intersections[i];
            float x1 = x_intersections[i + 1];

            if (x1 < x0) {
                float tmp = x0; x0 = x1; x1 = tmp;
            }

            for (float x = x0; x <= x1; x += stepX) {
                out_points[outIndex++] = (Point ){x, y};
            }

            // Ensure the last point is included (may be skipped due to floating-point step)
            if (x1 - x0 > 0.0001f && fmodf((x1 - x0), stepX) > 0.0001f) {
                out_points[outIndex++] = (Point ){x1, y};
            }
        }
    }

    return outIndex;
}