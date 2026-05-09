import numpy as np

def placeBlock(board, block, index, ort_index):
    board_save = board.copy()
    i, j, k = index
    #print("placing at", index)
    new_shape = block.shapeObjs[ort_index]
    s0, s1, s2 = new_shape.shape
    try:
        board[i:i+s0, j:j+s1, k:k+s2] = new_shape + board[i:i+s0, j:j+s1, k:k+s2]
        if 2 in board: 
            print("Placement failed: Block collision detected")
            return board_save, None
        return board, np.transpose(np.where(board != board_save))
    
    except ValueError:
        print("Placement failed: Block goes outside the bin")
        return board_save, None

def getPossibleSpaces(board, block): # make sure block is stripped
    # note that this possible spaces prioritizes speed to accuracy (makes blocks into rectangles)
    taken = np.zeros((board.shape[0]+1, board.shape[1],board.shape[2])) # overhead view of board + extra z layer
    untaken = taken.size
    possibleSpaces = {} #dict: key = z level, item is list of space tuples (gapSize, x coord, y coord, z coord)
    start_height = board.shape[0] - block.shape[0]

    #print("\n\n", taken)
    for z in range(len(board)-1, -1, -1): # go from top
        #print(z)
        zLayer = board[z]
        for r in range(len(zLayer)): # go by row index
            for c, space in enumerate(zLayer[r]): # go by space
                if space or taken[z+1, r, c]: 
                    taken[z, r, c] = 1
                    untaken -= 1

        #print("\n\n", taken)
        if z > start_height: continue
        if untaken > 0: # check only when block height fits and not all taken spaces are filled 
            level_spaces = []
            #print("TAKEN:")
            #print(taken)
            for r in range(taken.shape[1]-block.shape[1]+1):
                #print("slice", z, "row", r)
                gapSize = 0
                for c in range(taken.shape[2]-block.shape[2]+1):
                    spaces = taken[z:z+block.shape[0], r:r+block.shape[1], c:c+block.shape[2]]
                    #print(spaces)
                    if np.any(spaces+block > 1): # something conflicts
                        if block.shape[2] <= gapSize: 
                            #print("appended space", z, r, c)
                            level_spaces.append((gapSize, z, r, c-gapSize+block.shape[2]-1))
                            gapSize = 0
                            #print("found gap")
                        else:
                            #print("no gap", z, r, c)
                            gapSize = 0
                            #no gap found
                    else: 
                        #print("next space", z, r, c)
                        gapSize += 1 if gapSize > 0 else block.shape[2]
                        #print("no gap")
                if block.shape[2] <= gapSize: #including columns skipped
                    #print(gapSize)
                    level_spaces.append((gapSize, z, r, taken.shape[2]-gapSize))
                    #print("all gap")
            if level_spaces:
                possibleSpaces[z] = level_spaces
            else: 
                #print("broken")
                break #if no free spaces were added, there aren't going to be any more available

        else: 
            #print("taken is filled")
            break # stop scanning zlayers if taken is filled
    return possibleSpaces 

def findBestSpace(space_dicts): #space dicts are keyed by orientation, each item is another dict of spaces keyed by z level
    min_levels = np.array([(k, min(space_dicts[k].keys())) for k in space_dicts]) #finds lowest level reached for each dict (ort index, lowest z level for that dict)
    min_index = min(min_levels, key=lambda x: x[1]) #finds the index of the lowest level reached by all, min_index is (ort index, lowest z level for that dict)
    best_dict = space_dicts[min_index[0]] #gets the best dict
    return min(best_dict[min_index[1]], key=lambda x: x[0]), min_index[0] #returns space in that dict at that level w/ min gap

def flatten(block): #returns the indexes of the best orientations from block.shapeObjs for flattenning
    #minimize height first
    heights = [thing.shape[0] for thing in block.shapeObjs]
    best_orientations = [i for i, h in enumerate(heights) if h == min(heights)]

    #maximize floor space
    areas = [(i, np.sum(block.shapeObjs[i][0])) for i in best_orientations]
    return [ia[0] for ia in areas if ia[1] == max(areas, key=lambda ia: ia[1] )[1]]

def verticize(block): #returns the indexes of the best orientations from block.shapeObjs for flattenning
    #maximize height first
    heights = [thing.shape[0] for thing in block.shapeObjs]
    best_orientations = [i for i, h in enumerate(heights) if h == max(heights)]

    #minimize floor space
    areas = [(i, np.sum(block.shapeObjs[i][0])) for i in best_orientations]
    return [ia[0] for ia in areas if ia[1] == min(areas, key=lambda ia: ia[1] )[1]]


def horizontalFit(board, block, board_key):
    best_orientations = flatten(block) # list of shapeObjs indexes
    #print("best orientations:", best_orientations)

    possible_spaces = {}
    for o in best_orientations: #all rotations I want to try (rotates 90 degrees)
        possibs = getPossibleSpaces(board, block.shapeObjs[o])
        if possibs: possible_spaces[o] = possibs

    if not possible_spaces: 
        #print("No possible spaces")
        return board

    best_selection, ort_index = findBestSpace(possible_spaces)
    width, z, r, c = best_selection
   #print("z r c of gap is", (z, r, c))

    #print(f"using orientation number {ort_index+1}")
    #print(block.shapeObjs[ort_index], "\n\n")

    middle = width / 2 + c #finds index of middle of gap
    orientation_width = block.shapeObjs[ort_index].shape[2]
    
    if middle < orientation_width / 2: board, indexes = placeBlock(board, block, (z, r, c), ort_index) #place left
    else: board, indexes = placeBlock(board, block, (z, r, c+width-orientation_width), ort_index) #place right
    #print(board)
    block.placement = (board_key, indexes)
    return board

def verticalFit(board, block, board_key):
    best_orientations = verticize(block) # list of shapeObjs indexes
    #print("best orientations:", best_orientations)

    possible_spaces = {}
    for o in best_orientations: #all rotations I want to try (rotates 90 degrees)
        possibs = getPossibleSpaces(board, block.shapeObjs[o])
        if possibs: possible_spaces[o] = possibs

    if not possible_spaces: 
        #print("No possible spaces")
        return board

    best_selection, ort_index = findBestSpace(possible_spaces)
    width, z, r, c = best_selection
    #print("z r c of gap is", (z, r, c))

    #print(f"using orientation number {ort_index+1}")
    #print(block.shapeObjs[ort_index], "\n\n")

    middle = width / 2 + c #finds index of middle of gap
    orientation_width = block.shapeObjs[ort_index].shape[2]
    
    if middle < orientation_width / 2: board, indexes = placeBlock(board, block, (z, r, c), ort_index) #place left
    else: board, indexes = placeBlock(board, block, (z, r, c+width-orientation_width), ort_index) #place right
    #print(board)
    block.placement = (board_key, indexes)
    return board

def hybridFit(board, block, board_key): #start with corner fit and if that doesn't work, make it deep fit.
    best_orientations_flat = flatten(block) # list of shapeObjs indexes
    best_orientations_vertical = verticize(block)
    #print("best orientations:", best_orientations_flat+best_orientations_vertical)

    possible_spaces = {}
    for o in best_orientations_flat+best_orientations_vertical: #all rotations I want to try (rotates 90 degrees)
        possibs = getPossibleSpaces(board, block.shapeObjs[o])
        if possibs: possible_spaces[o] = possibs
    #for o in possible_spaces: print(o, possible_spaces[o])
    #quit()

    if not possible_spaces: 
        #print("No possible spaces")
        return board

    best_selection, ort_index = findBestSpace(possible_spaces)
    width, z, r, c = best_selection
    #print("z r c of gap is", (z, r, c))

    #print(f"using orientation number {ort_index+1}")
    #print(block.shapeObjs[ort_index], "\n\n")

    middle = width / 2 + c #finds index of middle of gap
    orientation_width = block.shapeObjs[ort_index].shape[2]
    
    if middle < orientation_width / 2: board, indexes = placeBlock(board, block, (z, r, c), ort_index) #place left
    else: board, indexes = placeBlock(board, block, (z, r, c+width-orientation_width), ort_index) #place right
    #print(board)
    block.placement = (board_key, indexes)
    return board

def holisitcFit(board, block, board_key): #instead of finding the best orienations, it runs through all of them

    possible_spaces = {}
    for o in range(len(block.shapeObjs)): #all orientations
        possibs = getPossibleSpaces(board, block.shapeObjs[o])
        if possibs: possible_spaces[o] = possibs
    #for o in possible_spaces: print(o, possible_spaces[o])
    #quit()

    if not possible_spaces: 
        #print("No possible spaces")
        return board

    best_selection, ort_index = findBestSpace(possible_spaces)
    width, z, r, c = best_selection
    #print("z r c of gap is", (z, r, c))

    #print(f"using orientation number {ort_index+1}")
    #print(block.shapeObjs[ort_index], "\n\n")

    middle = width / 2 + c #finds index of middle of gap
    orientation_width = block.shapeObjs[ort_index].shape[2]
    
    if middle < orientation_width / 2: board, indexes = placeBlock(board, block, (z, r, c), ort_index) #place left
    else: board, indexes = placeBlock(board, block, (z, r, c+width-orientation_width), ort_index) #place right
    #print(board)
    block.placement = (board_key, indexes)
    return board