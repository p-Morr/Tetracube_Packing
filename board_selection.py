import numpy as np
from blocks import Block

def firstFit(boards, block, start_board_volume):
    for k in boards:
        if boards[k][1] >= block.volume:
            return k, boards
    return None, boards

def bestFit(boards, block, start_board_volume):
    if len(boards)==0: 
        #print("\nboards too short\n")
        return None, boards
    
    bestSpace = start_board_volume+1
    bestIndex = -1
    for i in boards.keys():
        if boards[i][1] < bestSpace and boards[i][1] >= block.volume:
            bestSpace = boards[i][1]; bestIndex = i
    if bestIndex == -1: 
        #print(f"\nnone of the boards have enough space")
        return None, boards
    return bestIndex, boards