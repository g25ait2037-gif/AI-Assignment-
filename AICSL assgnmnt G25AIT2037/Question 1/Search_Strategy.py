import time
import heapq

def parse_input(filename):
    with open(filename, "r") as f:
        lines = f.read().strip().splitlines()
    start_raw = lines[0].split(":", 1)[1].strip()
    goal_raw = lines[1].split(":", 1)[1].strip()
    def to_flat(s):
        s = s.replace(";", "").replace(":", "").replace(" ", "")
        return s
    return to_flat(start_raw), to_flat(goal_raw)

def manhattan(state, goal):
    distance = 0
    for i, c in enumerate(state):
        if c == 'B': continue
        gi = goal.index(c)
        xi, yi = i // 3, i % 3
        gx, gy = gi // 3, gi % 3
        distance += abs(xi - gx) + abs(yi - gy)
    return distance

def get_neighbors(state):
    neighbors = []
    i = state.index('B')
    x, y = i // 3, i % 3
    moves = [(-1,0),(1,0),(0,-1),(0,1)] # up, down, left, right
    for dx, dy in moves:
        nx, ny = x + dx, y + dy
        if 0 <= nx < 3 and 0 <= ny < 3:
            ni = nx * 3 + ny
            lst = list(state)
            lst[i], lst[ni] = lst[ni], lst[i]
            neighbors.append(''.join(lst))
    return neighbors

def reconstruct_path(came_from, curr):
    path = [curr]
    while curr in came_from:
        curr = came_from[curr]
        path.append(curr)
    path.reverse()
    return path

def a_star(start, goal):
    t0 = time.time()
    heap = []
    heapq.heappush(heap, (manhattan(start, goal), 0, start))
    came_from = {}
    g_score = {start: 0}
    visited = set()
    states_explored = 0

    while heap:
        f, g, curr = heapq.heappop(heap)
        states_explored += 1
        if curr == goal:
            t1 = time.time()
            path = reconstruct_path(came_from, curr)
            return {
                "Success": True,
                "Heuristic": "Total Manhattan Distance (h_2)",
                "Parameters": {"HeuristicFunction": "Manhattan", "SearchAlgorithm": "A*"},
                "Path": path,
                "TotalStatesExplored": states_explored,
                "TotalTimeTaken": f"{t1-t0:.4f}s",
                "PathCost": len(path)-1
            }
        visited.add(curr)
        for neighbor in get_neighbors(curr):
            if neighbor in visited:
                continue
            tentative_g = g + 1
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = curr
                g_score[neighbor] = tentative_g
                f_score = tentative_g + manhattan(neighbor, goal)
                heapq.heappush(heap, (f_score, tentative_g, neighbor))
    t1 = time.time()
    return {
        "Success": False,
        "Heuristic": "Total Manhattan Distance (h_2)",
        "Parameters": {"HeuristicFunction": "Manhattan", "SearchAlgorithm": "A*"},
        "Path": [],
        "TotalStatesExplored": states_explored,
        "TotalTimeTaken": f"{t1-t0:.4f}s",
        "PathCost": None
    }

def pretty_path(path):
    def format_state(s):
        return [s[0:3], s[3:6], s[6:9]]
    return ["\n".join(format_state(state)) for state in path]

def write_output(filename, result):
    with open(filename, "w") as f:
        f.write(f"Success: {result['Success']}\n")
        f.write(f"Heuristic/Parameters used: {result['Heuristic']} {result['Parameters']}\n")
        f.write(f"(Sub)Optimal Path:\n")
        for state in pretty_path(result["Path"]):
            f.write(state + "\n---\n")
        f.write(f"Total States Explored: {result['TotalStatesExplored']}\n")
        f.write(f"Total Time Taken: {result['TotalTimeTaken']}\n")
        f.write(f"Path Cost: {result['PathCost']}\n")

if __name__ == "__main__":
    start, goal = parse_input("input.txt")
    result = a_star(start, goal)
    write_output("Output.txt", result)