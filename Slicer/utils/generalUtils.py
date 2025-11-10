

# --------------------------
#     INCLUDES
# --------------------------



# --------------------------
#      PUBLIC METHODS
# --------------------------

def clearFile(filename="commmands.txt"):
    with open(filename, 'w') as fout:
        fout.write("")
