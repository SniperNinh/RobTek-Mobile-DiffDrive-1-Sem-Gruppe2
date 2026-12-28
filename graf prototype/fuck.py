import json

with open("simple_graph_adjacency_list.json", "r", encoding="utf-8") as f:
    adj_list = json.load(f)

def get_complete_path(route: list[str]):
    
    path = []
    total_cost = 0

    for i in range(len(route)-1):
        sub_path = adj_list[route[i]][route[i+1]][1]
        total_cost += adj_list[route[i]][route[i+1]][0]
        for node in sub_path:
            if len(path) != 0:
                if path[-1] != node:
                    path.append(node)
            else:
                path.append(node)

    return total_cost, path

path = ["START", "1", "W4", "W3", "W5", "W1", "W2", "2", "R4", "R3", "R2", "R1", "R5"]

path = [
    "START",
    "P1",
    "P2",
    "P3",
    "1",
    "P3",
    "P2",
    "W5",
    "P2",
    "P3",
    "1",
    "P3",
    "P9",
    "P8",
    "P13",
    "P12",
    "P15",
    "P21",
    "W4",
    "P21",
    "P20",
    "P16",
    "P17",
    "P18",
    "2",
    "P18",
    "P17",
    "P14",
    "R5",
    "P14",
    "P17",
    "P18",
    "2",
    "P18",
    "P19",
    "P22",
    "R4",
    "P22",
    "P19",
    "P18",
    "2",
    "P18",
    "P19",
    "P22",
    "P24",
    "R3",
    "P24",
    "P22",
    "P19",
    "P18",
    "2",
    "P18",
    "P17",
    "P16",
    "P10",
    "P8",
    "P9",
    "R2",
    "P9",
    "P3",
    "1",
    "P3",
    "P9",
    "P8",
    "P13",
    "W3",
    "P13",
    "P8",
    "P9",
    "P3",
    "1",
    "P3",
    "P2",
    "P1",
    "P5",
    "P6",
    "W1",
    "P6",
    "P5",
    "P1",
    "P2",
    "P3",
    "1",
    "P3",
    "P2",
    "P1",
    "P5",
    "P6",
    "P11",
    "W2",
    "P11",
    "P14",
    "P17",
    "P18",
    "2",
    "P18",
    "P17",
    "P14",
    "P11",
    "P6",
    "R1"
]

simple_path = []

for i in path:
    if "W" in i or "R" in i or i == "START" or i == "1" or i == "2":
        simple_path.append(i)


from random import shuffle


optimal_length = 10000
optimal = None
for i in range(4000000):

    reds = ["R1", "R2", "R3", "R4", "R5"]
    whites = ["W1", "W2", "W3", "W4", "W5"]
    shuffle(reds)
    shuffle(whites)
    result = ["START", "1"] + whites + ["2"] + reds
    
    path = get_complete_path(result)

    if path[0] < optimal_length:
        optimal = path

print(optimal)