# Makefile for building C libraries (Windows - MinGW)

# Compiler and flags
CC = gcc
CFLAGS = -O3 -Wall -Wextra -shared -I$(INC_DIR)
MKDIR = mkdir

# Directories
BIN_DIR = bin
SRC_DIR = src
INC_DIR = include
UTILS_DIR = utils

# Libraries
INDEX_MANAGEMENT_TARGET      = $(BIN_DIR)/libPolyIndexManagement.dll
MEMORY_MANAGEMENT_TARGET     = $(BIN_DIR)/libPolyMemoryManagement.dll
VISUALIZATION_TARGET         = $(BIN_DIR)/libPolyVisualization.dll
MANIPULATION_TARGET          = $(BIN_DIR)/libPolyManipulation.dll
MERGE_UTILS_TARGET           = $(BIN_DIR)/libPolyMergeUtils.dll
CONNECTION_TARGET            = $(BIN_DIR)/libPolyConnections.dll
MAIN_MERGE_TARGET            = $(BIN_DIR)/libPolyMainMerge.dll
SLICE_TARGET                 = $(BIN_DIR)/libSlice.dll

# Source Files                
INDEX_MANAGEMENT_SRC         = $(UTILS_DIR)/indexPolyManagement.c      
MEMORY_MANAGEMENT_SRC        = $(UTILS_DIR)/memoryManagement.c
VISUALIZATION_SRC            = $(UTILS_DIR)/visualization.c 
MANIPULATION_SRC             = $(UTILS_DIR)/polygonManipulation.c
MERGE_UTILS_SRC              = $(UTILS_DIR)/mergePolyUtils.c
CONNECTION_SRC               = $(UTILS_DIR)/connection.c               
MAIN_MERGE_SRC               = $(SRC_DIR)/mergePolygon.c
SLICE_SRC                    = $(SRC_DIR)/slice.c             

# Header Files                
INDEX_MANAGEMENT_HEADER      = $(INC_DIR)/indexPolyManagement.h    
MEMORY_MANAGEMENT_HEADER     = $(INC_DIR)/memoryManagement.h
VISUALIZATION_HEADER         = $(INC_DIR)/visualization.h
MANIPULATION_HEADER          = $(INC_DIR)/polygonManipulation.h
MERGE_UTILS_HEADER           = $(INC_DIR)/mergePolyUtils.h
CONNECTION_HEADER            = $(INC_DIR)/connection.h      
MAIN_MERGE_HEADER            = $(INC_DIR)/mergePolygon.h  
SLICE_HEADER                 = $(INC_DIR)/slice.h         

# Build all
all: $(BIN_DIR) \
     $(INDEX_MANAGEMENT_TARGET) \
     $(MEMORY_MANAGEMENT_TARGET) \
     $(VISUALIZATION_TARGET) \
     $(MANIPULATION_TARGET) \
     $(MERGE_UTILS_TARGET) \
     $(CONNECTION_TARGET) \
     $(MAIN_MERGE_TARGET) \
     $(SLICE_TARGET)
	@echo [Build] Successfully built

# Create bin directory if it doesn't exist
$(BIN_DIR):
	@if not exist $(BIN_DIR) $(MKDIR) $(BIN_DIR)

# Index management library
$(INDEX_MANAGEMENT_TARGET): $(INDEX_MANAGEMENT_SRC) $(INDEX_MANAGEMENT_HEADER)
	$(CC) $(CFLAGS) -o $@ $<

# Memory management library
$(MEMORY_MANAGEMENT_TARGET): $(MEMORY_MANAGEMENT_SRC) $(MEMORY_MANAGEMENT_HEADER)
	$(CC) $(CFLAGS) -o $@ $<

# Visualization library
$(VISUALIZATION_TARGET): $(VISUALIZATION_SRC) $(VISUALIZATION_HEADER)
	$(CC) $(CFLAGS) -o $@ $<

# Manipulation library
$(MANIPULATION_TARGET): $(MANIPULATION_SRC) $(MANIPULATION_HEADER) | $(INDEX_MANAGEMENT_TARGET)
	$(CC) $(CFLAGS) -I$(INC_DIR) -L$(BIN_DIR) -o $@ $< -lPolyIndexManagement

# Merge utils library
$(MERGE_UTILS_TARGET): $(MERGE_UTILS_SRC) $(MERGE_UTILS_HEADER) | $(MANIPULATION_TARGET)
	$(CC) $(CFLAGS) -I$(INC_DIR) -L$(BIN_DIR) -o $@ $< -lPolyManipulation

# Connections library
$(CONNECTION_TARGET): $(CONNECTION_SRC) $(CONNECTION_HEADER) | $(MANIPULATION_TARGET)
	$(CC) $(CFLAGS) -I$(INC_DIR) -L$(BIN_DIR) -o $@ $< -lPolyManipulation

# Main merge library
$(MAIN_MERGE_TARGET): $(MAIN_MERGE_SRC) $(MAIN_MERGE_HEADER) | $(CONNECTION_TARGET) $(MERGE_UTILS_TARGET) $(MANIPULATION_TARGET)
	$(CC) $(CFLAGS) -I$(INC_DIR) -L$(BIN_DIR) -o $@ $< -lPolyConnections -lPolyMergeUtils -lPolyManipulation

# Slice library
$(SLICE_TARGET): $(SLICE_SRC) $(SLICE_HEADER)
	$(CC) $(CFLAGS) -o $@ $<

# Clean everything
clean:
	@if exist $(BIN_DIR)\*.dll del /Q $(BIN_DIR)\*.dll
	@echo Clean Done.