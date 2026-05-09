import random

def noSort(blocks):
    return blocks

def volumeSort(blocks): #sorts by min to max volume
    sorted_array = []
    while blocks:
        min_vol = blocks[0]
        for block in blocks:
            if min_vol.volume > block.volume:
                min_vol = block
        blocks.remove(min_vol)
        sorted_array.append(min_vol)
    return sorted_array

def surfaceAreaSort(blocks): #sorts by min to max area
    sorted_array = []
    while blocks:
        min_area = blocks[0]
        for block in blocks:
            if min_area.area > block.area:
                min_area = block
        blocks.remove(min_area)
        sorted_array.append(min_area)
    return sorted_array

def randomSort(blocks):
    random.shuffle(blocks)
    return blocks