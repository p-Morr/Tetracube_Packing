import numpy as np
import tkinter as tk
import sys
import random
import matplotlib.pyplot as plt
import ast
import time
import statistics

import blocks
import visual_plot
import display
import block_ordering
import board_selection
import block_placement

" The heuristics I'm using each time "
orderBlocks = block_ordering.volumeSort #noSort #surfaceAreaSort #randomSort
selectBin = board_selection.bestFit #bestFit
packBlock = block_placement.hybridFit #hybridFit #verticalFit #holisitcFit

orderings = [block_ordering.volumeSort, block_ordering.surfaceAreaSort, block_ordering.randomSort]; orderings_str = ['volumeSort', 'surfaceAreaSort', 'randomSort']
selections = [board_selection.firstFit, board_selection.bestFit]; selections_str = ['firstFit', 'bestFit']
packings = [block_placement.horizontalFit, block_placement.verticalFit, block_placement.hybridFit, block_placement.holisitcFit]; packings_str = ['horizontalFit', 'verticalFit', 'hybridFit', 'holisitcFit']

order_dict = {'volumeSort':block_ordering.volumeSort, 'surfaceAreaSort': block_ordering.surfaceAreaSort, 'randomSort':block_ordering.randomSort}
select_dict = {'firstFit':board_selection.firstFit, 'bestFit': board_selection.bestFit}
pack_dict = {'horizontalFit': block_placement.horizontalFit, 'verticalFit': block_placement.verticalFit, 'hybridFit': block_placement.hybridFit, 'holisitcFit': block_placement.holisitcFit}


def runPacking(dims, block_types):
    #setup
    #print("running packing...")
    starting_block_count = len(block_types)
    start_board_volume = dims[0]*dims[1]*dims[2] #length*width*height
    boards = {0: (np.zeros((dims[2], dims[0], dims[1]), dtype=int), start_board_volume)} #start with one bin
    blocks_array = []
    for i, typ in enumerate(block_types):
        if typ[1] != 0:
            new_block = blocks.Block(f"Block#{i+1}", typ[0], typ[1])

            if all([sorted(list(new_block.shapeObjs[0].shape))[i] <= sorted(list(dims))[i] for i in range(3)]): 
                blocks_array.append(new_block) #create all block objects
            #else:
                #print(f"Block number {i+1} omitted")

    blocks_array = orderBlocks(blocks_array)
    #print("starting board:")
    #print(boards[0][0])

    #start trying to pack
    packed_blocks = []
    num_boards = 1
    while blocks_array: 
        #print(f"{len(blocks_array)} blocks left to pack")
        block = blocks_array.pop() #get one on the end
        popped_boards = {}
        #print("*******************\n"); print(block.idStr); print(block.shapeObjs[0])

        added_board = 0
        removed_block = False

        while block.placement is None:

            if added_board == 10: sys.exit("Stopping script...") 
            #print("\ncurrent boards to choose from:"); print(boards)
            board_key, boards = selectBin(boards, block, start_board_volume) #select board to place on

            if board_key is None: 
                #print("added board")
                board = np.zeros((dims[2], dims[0], dims[1]), dtype=int)
                space = start_board_volume
                board_key = num_boards
                num_boards+=1
                added_board +=1

            else: 
                #print("\nfound board"); print(board_key); print(boards[board_key])
                board, space = boards.pop(board_key)

            board = packBlock(board, block, board_key)
            if block.placement is None and added_board: #if made an empty board and block doesn't fit, get rid of it
                #print("block removed")
                removed_block = True
                break
            popped_boards[board_key] = (board, space)
        
        #print("\n block packed or removed")
        #print(board)
        if not removed_block:
            packed_blocks.append(block)

        for k in popped_boards:
            if k == board_key: boards[k] = (board, space-block.volume)
            else: boards[k] = popped_boards[k]
        #print('*************************')

    #send to display right here to display the packing plan
    #print(); print(board)
    #visual_plot.display_board(board, packed_blocks, 0)
    return boards, packed_blocks, (len(packed_blocks), starting_block_count)

def main():
    global orderBlocks, selectBin, packBlock

    if len(sys.argv) == 1:
        root = tk.Tk()
        start_app = display.StartDisplay(root)
        root.mainloop()

    if sys.argv[1:] and sys.argv[1] == 'manual':
        board = np.zeros((15,15,15), dtype=int)

        block1 = blocks.Block(f"Block#{1}", 3, 1)
        board, editted_indices = block_placement.placeBlock(board, block1, (2,4,9), 2)
        block1.placement = (0, editted_indices)

        block2 = blocks.Block(f"Block#{2}", 3, 2)
        board, editted_indices = block_placement.placeBlock(board, block2, (2,4,2), 2)
        block2.placement = (0, editted_indices)

        visual_plot.display_board(board, [block1, block2], 0)
        plt.show()

    elif len(sys.argv)==2 and sys.argv[1] == 'test':
        print("testing...")
        print(sys.argv)
        boards, packed_blocks, block_ratio = runPacking((6,6,4), [(3, 2), (2, 2), (5, 1), (1, 2), (7, 2), (6, 1), (2, 1), (7, 1), (7, 1), (2, 1)])
        for k in boards:
            visual_plot.display_board(boards[k][0], packed_blocks, k)
            plt.show()

    elif sys.argv[1:] and sys.argv[1] == 'test_random':
        print("testing randoms...")
        randoms = [(int(random.random()*8)+1, int(random.random()*2)+1) for x in range(20)]
        #print(randoms)
        boards, packed_blocks, block_ratio = runPacking((10,6,6), randoms)
        for k in boards:
            fig = visual_plot.display_board(boards[k][0], packed_blocks, k)
            plt.show()

    elif len(sys.argv) > 2 and sys.argv[1] == 'testing':
        testing_data = ast.literal_eval(sys.argv[2])
        orderBlocks = order_dict[sys.argv[3]]; selectBin = select_dict[sys.argv[4]]; packBlock = pack_dict[sys.argv[5]]

        boards, packed_blocks, block_ratio = runPacking(testing_data[0], testing_data[1])
        for key in boards: 
            visual_plot.display_board(boards[key][0], packed_blocks, key)
            plt.close()

        print(len(boards))
        print(block_ratio[0])
        print(block_ratio[1])



if __name__ == "__main__":
    main()