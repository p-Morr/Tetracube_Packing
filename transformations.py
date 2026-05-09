import numpy as np
import blocks

def rotateZ(block):
    return np.array([np.rot90(layer) for layer in block])

def rotateX(block):
    dim = np.size(block, axis=0)
    #convert to z layers by taking each column and creating block: (layer1, col1) + (layer2, col1)... = new x layer
    converted_x = np.array([block[:,:,i] for i in range(dim)])
    #rotate each layer
    rotated = np.array([np.rot90(layer) for layer in converted_x])
    #convert back to x layers by taking each index and making row: (layer 1, index 1) + (layer2, index2)... = new layer1 row
    return np.array([[rotated[:,j,i] for i in range(dim)] for j in range(dim)])

def rotateY(block):
    dim = np.size(block, axis=0)
    #convert to y layers by taking bottom row of each layer into a new layer
    converted_y = np.array([block[:, i, :] for i in range(dim-1, -1, -1)])
    #rotate each layer
    rotated = np.array([np.rot90(layer) for layer in converted_y])
    #convert back to x layers by 
    return np.array([rotated[::-1,i, :] for i in range(dim)])
