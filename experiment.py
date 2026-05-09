import tkinter as tk
from tkinter import ttk
import numpy as np
import blocks
import transformations
import block_placement
import random
import matplotlib.pyplot as plt
import ast
import statistics

import matplotlib.pyplot as plt
import numpy as np

with open("results1_scannable", "r") as f:
    for line in f:
        line_list = line.strip().split(", ")
        print(line_list[5])
quit()

with open("tests4.txt", "w") as f:
    for x in range(30):
        f.write(str([(24,40,24), [(int(random.random()*8)+1, int(random.random()*6)+1) for x in range(100)]])+"\n")

'''
1. 30 will use just basic scalings (1-2) and a medium sized box (4x5x6), << testing normal
2. 30 will use no scalings (aka just scaling of 1) but be a very small space to pack (3*3*2), << testing multiple bins
3. 30 will use no scalings (aka just scaling of 1) but be a very large space to pack (24x40x24), << stress testing 
4. 30 will be a much wider range of scalings (1-6) in a large space (24x40x24) << testing irl
(The large spaces are supposed to be the dimensions of the U-haul small moving truck scaled to 3 inches)
'''

quit()

board = np.zeros((5, 5, 5), dtype=int)
print(board.size)
block1 = blocks.Block(f"Block#{1}", 3)
block2 = blocks.Block(f"Block#{1}", 2)
board = block_placement.cornerFit(board, block1)
print("*********************************")
print(board)
board = block_placement.cornerFit(board, block2)

def main():
    print("doing something")

if __name__ == "__main__":
    main()