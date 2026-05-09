import numpy as np 

#below is the basic shapes in 1x size

shape1 = np.array((
    ((0, 0, 0, 0),
     (0, 0, 0, 0),
     (0, 0, 0, 0),
     (0, 0, 0, 0)),

    ((0, 1, 0, 0),
     (0, 1, 0, 0),
     (0, 1, 0, 0),
     (0, 1, 0, 0)),
    
    ((0, 0, 0, 0),
     (0, 0, 0, 0),
     (0, 0, 0, 0),
     (0, 0, 0, 0)),

    ((0, 0, 0, 0),
     (0, 0, 0, 0),
     (0, 0, 0, 0),
     (0, 0, 0, 0)),
))

shape2 = np.array((
    ((0, 0, 0),
     (0, 0, 0),
     (0, 0, 0)),

    ((0, 1, 1),
     (0, 1, 0),
     (0, 1, 0)),

    ((0, 0, 0),
     (0, 0, 0),
     (0, 0, 0)),
))

shape3 = np.array((
    ((0, 0, 0),
     (0, 1, 0),
     (0, 0, 0)),

    ((0, 0, 0),
     (0, 1, 1),
     (0, 0, 0)),

    ((0, 0, 0),
     (0, 1, 0),
     (0, 0, 0)),
))

shape4 = np.array((
    ((0, 0),
     (0, 0)),

    ((1, 1),
     (1, 1)),
))

shape5 = np.array((
    ((0, 0, 0),
     (0, 0, 0),
     (0, 0, 0)),

    ((0, 0, 0),
     (1, 1, 0),
     (0, 1, 1)),

    ((0, 0, 0),
     (0, 0, 0),
     (0, 0, 0)),
))

shape6 = np.array((
    ((0, 0),
     (0, 1)),

    ((0, 1),
     (1, 1)),
))

shape7 = np.array((
    ((0, 1),
     (0, 1)),

    ((0, 0),
     (1, 1)),
))

shape8 = np.array((
    ((1, 0),
     (1, 0)),

    ((0, 0),
     (1, 1)),
))

shapes = [None, shape1, shape2, shape3, shape4, shape5, shape6, shape7, shape8]

def trimBlankSpace(block):
    block = block[np.any(block != 0, axis=(1, 2))] #trim layers
    block = block[:, :, np.any(block != 0, axis=(0,1))] #trim columns
    block = block[:, np.any(block != 0, axis=(0,2)), :] #trim rows
    return block

def rotateZ(block, n):
    for x in range(n):
        block = np.array([np.rot90(layer) for layer in block])
    return block

def rotateY(block, n):
    dim = np.size(block, axis=0)
    for x in range(n):
        converted_x = np.array([block[:,:,i] for i in range(dim)])
        rotated = np.array([np.rot90(layer) for layer in converted_x])
        block = np.array([[rotated[:,j,i] for i in range(dim)] for j in range(dim)])
    return block

def rotateX(block, n):
    dim = np.size(block, axis=0)
    for x in range(n):
        converted_y = np.array([block[:, i, :] for i in range(dim-1, -1, -1)])
        rotated = np.array([np.rot90(layer) for layer in converted_y])
        block = np.array([rotated[::-1,i, :] for i in range(dim)])
    return block

class Block:
    def __init__(self, i, t, s):
        self.idStr = i #string in the form of "Block#_" for IDing purposes
        self.type = t #integer 1-8
        self.scale = s
        self.shapeObjs = self.find_orientations(np.kron(shapes[t], np.ones((s, s, s))))
        self.volume = np.count_nonzero(self.shapeObjs[0] == 1)
        self.area = self.calculateSurfaceArea()
        self.placement = None
        self.orientation = None

    def calculateSurfaceArea(self):
        padded_volume = np.pad(self.shapeObjs[0], pad_width=1, mode='constant', constant_values=0)

        d_x = np.abs(padded_volume[:-1, :, :] - padded_volume[1:, :, :])
        d_y = np.abs(padded_volume[:, :-1, :] - padded_volume[:, 1:, :])
        d_z = np.abs(padded_volume[:, :, :-1] - padded_volume[:, :, 1:])
    
        surface_area = np.sum(d_x) + np.sum(d_y) + np.sum(d_z)
    
        return surface_area
    
    def find_orientations(self, shape):
        all_orientations = []
        for i in range(4): all_orientations.append(trimBlankSpace(rotateX(shape, i)))
        shape = rotateZ(shape, 1)
        for i in range(4): all_orientations.append(trimBlankSpace(rotateY(shape, i)))
        shape = rotateZ(shape, 1)
        for i in range(4): all_orientations.append(trimBlankSpace(rotateX(shape, i)))
        shape = rotateZ(shape, 1)
        for i in range(4): all_orientations.append(trimBlankSpace(rotateY(shape, i)))
        shape = rotateX(shape, 1)
        for i in range(4): all_orientations.append(trimBlankSpace(rotateZ(shape, i)))
        shape = rotateX(shape, 2)
        for i in range(4): all_orientations.append(trimBlankSpace(rotateZ(shape, i)))

        #now get rid of the duplicates
        unique_arrays = []
        for arr in all_orientations:
            is_duplicate = False
            for unique_arr in unique_arrays:
                if np.array_equal(arr, unique_arr):
                    is_duplicate = True
                    break
            if not is_duplicate:
                unique_arrays.append(arr)

        return unique_arrays
    
    def getHeight(self):
        return self.shapeObj.shape[0]
