import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.patches as mpatches

COLORS = ['#fc0303', "#fa8100", "#fceb03", "#03fc20", "#03fcf4", "#0324fc", "#fc03fc"]

def display_board(board, placed_blocks, board_key):

    voxelarray = np.transpose(board, (1, 2, 0)).reshape((board.shape[1], board.shape[2], board.shape[0]))

    legend_handles = []

    colors = np.empty(voxelarray.shape, dtype=object)
    colors[:] = 'lightgray'

    for i, block in enumerate(placed_blocks):
        if block.placement[0] == board_key:
            for z, x, y in block.placement[1]:
                colors[x, y, z] = COLORS[i%7]
            legend_handles.append(mpatches.Patch(color=COLORS[i%7], label=block.idStr+f' : Type {block.type}', alpha=0.6))
    
    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111, projection='3d')
    ax.voxels(voxelarray, facecolors=colors, edgecolor='k', alpha=0.6)

    ax.set_xlim(0, voxelarray.shape[0])
    ax.set_ylim(0, voxelarray.shape[1])
    ax.set_zlim(0, voxelarray.shape[2])

    ax.set_aspect('equal')
    box = ax.get_position()
    ax.set_position([box.x0, box.y0, box.width * 0.8, box.height])
    ax.set_title("Tetracube Packing Plan Output")
    lg = ax.legend(loc='center left', bbox_to_anchor=(1.05, 0.4), fancybox=True, handles=legend_handles, ncol=1) #change numb columns later

    return fig

#example_board = np.zeros((5, 5, 5), dtype=int)
#shapes = []
#example_board, editted_indices = place_block(example_board, transformations.rotateZ(transformations.rotateY(transformations.rotateY(blocks.shape8))), (0,0,0))
#shapes.append(editted_indices)
#example_board, editted_indices = place_block(example_board, blocks.shape8, (0,0,0))
#shapes.append(editted_indices)
#print(shapes)
#display_board(example_board, shapes)

