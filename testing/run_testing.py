import subprocess
import sys
import time
import statistics

orderings_str = ['volumeSort', 'surfaceAreaSort', 'randomSort']
selections_str = ['firstFit', 'bestFit']
packings_str = ['horizontalFit', 'verticalFit', 'hybridFit', 'holisitcFit']

#checked = 19

def main():

    print("im running")

    if len(sys.argv) == 1: 
        print("too short")
        sys.exit()

    test_type = sys.argv[1]

    with open("tests"+test_type+".txt", "r") as f: #read testing file
        file_lines = [line.strip() for line in f]

    for i,o in enumerate(orderings_str):
        for j,s in enumerate(selections_str):
            for k,p in enumerate(packings_str):
                #if i*8 + j*4 + k+1 <= checked: continue
                print(o, s, p)

                scores = []
                times = []
                ratios = []

                for testing_data in file_lines:
                    start_time = time.perf_counter()

                    "the actual packing and visual creating"
                    result = subprocess.run(["python", "tetra_packing.py", "testing", testing_data, o, s, p], cwd="..", capture_output=True, text=True)

                    times.append(time.perf_counter()-start_time)

                    polished = result.stdout.strip().split("\n")
                    scores.append(int(polished[0]))
                    ratios.append(int(polished[1])/int(polished[2]))
                
                with open("results"+test_type+".txt", "a") as f:
                        with open("results"+test_type+"_scannable.txt", "a") as g:
                            f.write(f"{orderings_str[i]} + {selections_str[j]} + {packings_str[k]}:\n"+
                                    f'\tAverage score: {statistics.mean(scores)} bins, SD: {statistics.stdev(scores)}\n'+
                                    f'\tAverage time: {statistics.mean(times)} seconds, SD: {statistics.stdev(times)}\n'+
                                    f'\tAverage block ratio: {statistics.mean(ratios)*100}% blocks packed, SD: {statistics.stdev(ratios)*100}%\n')
                            g.write(f'{i*8 + j*4 + k+1}, {statistics.mean(scores)}, {statistics.stdev(scores)}, '+
                                    f'{statistics.mean(times)}, {statistics.stdev(times)}, '+
                                    f'{statistics.mean(ratios)}, {statistics.stdev(ratios)}\n')


if __name__ == "__main__":
    main()