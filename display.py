import tkinter as tk
from tkinter import ttk
import tetra_packing
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import matplotlib.patches as mpatches
import visual_plot

COLORS = ['#fc0303', "#fa8100", "#fceb03", "#03fc20", "#03fcf4", "#0324fc", "#fc03fc"]

class StartDisplay:

    def __init__(self, root):
        self.root = root
        self.root.title("Tetracube Packing Input Dimensions")
        self.root.geometry("1000x800")

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.boxDims = []
        self.objects = []
        self.submit_button = None
        self.obj_table_frame = None

        self.display_num = 1

        self.setup_ui()

    def on_closing(self):
        plt.close('all') # Close all matplotlib figures
        self.root.quit()      # Stop the Tkinter main loop
        self.root.destroy() 

    def setup_ui(self):
        #image of block types
        img = tk.PhotoImage(file="tetracube_labels.png")
        image_label = tk.Label(self.root, image=img)
        image_label.image = img
        image_label.pack(side=tk.TOP)
        
        #Label to input dims
        box_label = tk.Label(self.root, text="Enter dimensions of container:", font=("Helvetica", 16), padx=10, pady=10)
        box_label.pack(side=tk.TOP)

        #table to input dims
        box_table_frame = tk.Frame(self.root, padx=10, pady=10)
        box_table_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=0)
        for j, header_text in enumerate(["Width(x)", "Length(y)", "Height(z)"]):
            header_label = tk.Label(box_table_frame, text=header_text, font=("Helvetica", 10, "bold"), relief="raised", padx=5, pady=5)
            header_label.grid(row=0, column=j, sticky="nsew")
        for j in range(3):
            cell_entry = tk.Entry(box_table_frame, width=15, relief="sunken")
            cell_entry.grid(row=1, column=j, sticky="nsew", padx=2, pady=2)
            self.boxDims.append(cell_entry)
        [box_table_frame.grid_columnconfigure(j, weight=1) for j in range(3)]

        #Input for # of objects 
        input_frame = tk.Frame(self.root, padx=10, pady=10)
        input_frame.pack(side=tk.TOP, fill=tk.X)
        rows_label = tk.Label(input_frame, text="Enter number of objects to pack:", font=("Helvetica", 16))
        rows_label.pack(side=tk.LEFT)
        self.rows_entry = tk.Entry(input_frame, width=10)
        self.rows_entry.pack(side=tk.LEFT, padx=5)
        create_button = tk.Button(input_frame, text="Create Table", command= self.create_table)
        create_button.pack(side=tk.LEFT, padx=5)

        #Status Label to display messages
        self.status_label = tk.Label(self.root, text="", font=("Helvetica", 24, "bold"), bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)

        #Frame for two subframes
        obj_frame = tk.Frame(self.root, padx=10, pady=10)
        obj_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        obj_frame.columnconfigure(0, weight=2)
        obj_frame.columnconfigure(1, weight=1)
        obj_frame.rowconfigure(0, weight=1)

        #Frame for objects table
        self.obj_table_frame = tk.Frame(obj_frame, padx=10, pady=10) #,   bg = 'skyblue'
        self.obj_table_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        #Frame for packing plan buttons
        self.packing_frame = tk.Frame(obj_frame, padx=10, pady=10)#, bg="salmon"
        self.packing_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

    def create_table(self):
        try:
            num_rows = int(self.rows_entry.get())
            if num_rows <= 0:
                self.status_label.config(text="Please enter a positive number.", fg="red")
                return

            for widget in self.obj_table_frame.winfo_children():
                self.objects = []
                widget.destroy()

            #set up for scroll bar
            canvas = tk.Canvas(self.obj_table_frame)
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar = ttk.Scrollbar(self.obj_table_frame, orient=tk.VERTICAL, command=canvas.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y, expand=0)
            canvas.configure(yscrollcommand=scrollbar.set)
            inner_frame = tk.Frame(canvas)
            inner_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=inner_frame, anchor="nw")

            self.status_label.config(text=f"Creating table with {num_rows} rows...", fg="green")

            headers = ["Object ID", "Shape Type (1-8)", "Size Factor"]
            for j, header in enumerate(headers): #implement sizing later
                label = tk.Label(inner_frame, text=header, relief=tk.RIDGE, width=15, bg='lightgray')
                label.grid(row=0, column=j, sticky="nsew")

            # Create Entry widgets
            for i in range(num_rows):
                row_entries = []
                for j in range(len(headers)-1):
                    entry = tk.Entry(inner_frame, width=15, justify='center')
                    entry.grid(row=i + 1, column=j + 1, sticky="nsew", padx=5, pady=5)
                    row_entries.append(entry)
                self.objects.append(row_entries)
                row_label = tk.Label(inner_frame, text=str(i+1).zfill(4), relief=tk.RIDGE, padx=5, pady=5)
                row_label.grid(row=i+1, column=0, sticky="nsew")
            
            if not self.submit_button:
                self.submit_button = tk.Button(self.root, text="Create Packing Plan", command=self.start_packing)
                self.submit_button.pack(pady=10)

        except ValueError:
            self.status_label.config(text="Invalid input. Please enter a positive integer.", fg="red")

    def display_board(self, fig, board_num):
        new_window = tk.Toplevel(self.root)
        new_window.title(f"Bin {board_num+1} Diagram")
        new_window.geometry("900x500")

        def on_closing():
            plt.close(fig) 
            new_window.destroy()

        new_window.protocol("WM_DELETE_WINDOW", on_closing)

        canvas = FigureCanvasTkAgg(fig, master=new_window)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)
        
    def load_plans(self, boards, packed_blocks):
        for widget in self.packing_frame.winfo_children():
                widget.destroy()

        #set up for scroll bar
        canvas = tk.Canvas(self.packing_frame)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)
        scrollbar = ttk.Scrollbar(self.packing_frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, expand=0)
        canvas.configure(yscrollcommand=scrollbar.set)
        inner_frame = tk.Frame(canvas)
        inner_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner_frame, anchor="nw")

        for k in boards:
            print("\n\n\n");print(boards[k][0])
            fig = visual_plot.display_board(boards[k][0], packed_blocks, k)
            pack_button = tk.Button(inner_frame, text=f"View Bin {k+1}", command=lambda figo=fig, index=k:self.display_board(figo, index))
            pack_button.grid(row=k, padx=5, pady=5)

    def start_packing(self):
        box_dimensions = [int(s.get()) for s in self.boxDims]

        if not all(x > 0 for x in box_dimensions):
            self.status_label.config(text="Please enter a positive integer for the box dimensions.", fg="red")
            return
        
        try: 
            tetracube_shapes = [int(r[0].get()) for r in self.objects]
        except ValueError:
            self.status_label.config(text="Invalid input. Please enter only positive integers for all entries.", fg="red")
            return
        
        if not all(x > 0 and x < 9 for x in tetracube_shapes):
            self.status_label.config(text="Please enter a positive integer 1-8 for all shapes.", fg="red")
            return
        
        try: 
            tetracube_sizes = [1 if r[1].get() == '' else int(r[1].get()) for r in self.objects]
        except ValueError:
            self.status_label.config(text="Invalid input. Please enter only positive integers for all entries.", fg="red")
            return
        
        if not all(x > -1 for x in tetracube_sizes):
            self.status_label.config(text="Please enter only positive size factors.", fg="red")
            return
        
        shapes_and_sizes = [(tetracube_shapes[i], tetracube_sizes[i]) for i in range(len(tetracube_shapes))]
        self.status_label.config(text=f"Creating packing plan...", fg="green")
        boards, packed_blocks, block_ratio = tetra_packing.runPacking(box_dimensions, shapes_and_sizes)

        if len(boards) > 0:
            self.status_label.config(text=f"Packing plan {self.display_num} generated. {block_ratio[0]} out of {block_ratio[0]} blocks packed.", fg="green")
            self.display_num += 1
            self.load_plans(boards, packed_blocks)
        else:
            self.status_label.config(text="Packing plan not able to generate", fg="red")
