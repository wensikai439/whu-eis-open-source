import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体显示中文
matplotlib.rcParams['axes.unicode_minus'] = False    # 正确显示负号
# 节点名称
NODES = [
    "运维中心", "东门", "南门", "北门", "一食堂", "二食堂", "三食堂",
    "梅苑1栋", "菊苑1栋", "教学2楼", "教学4楼", "计算机学院",
    "工程中心", "网球场", "体育馆", "校医院"
]

# 距离矩阵
DISTANCE_MATRIX = np.array([
    [0.0, 1132.96, 2289.38, 589.92, 1627.32, 2059.32, 1864.63, 2421.07, 1397.97, 1485.43, 1576.9, 910.34, 527.34, 1170.15, 1090.95, 2400.65],
    [1132.96, 0.0, 1507.91, 1287.93, 1308.74, 1718.11, 1083.16, 1850.29, 1550.93, 703.96, 795.43, 1105.18, 605.62, 1323.11, 1788.96, 2059.44],
    [2289.38, 1507.91, 0.0, 2209.33, 1024.1, 994.84, 501.09, 633.08, 1629.49, 1254.04, 963.2, 2067.43, 1762.04, 1525.8, 2167.57, 870.2],
    [589.92, 1287.93, 2209.33, 0.0, 1185.23, 1617.22, 1708.24, 1978.98, 955.87, 1640.4, 1731.87, 551.29, 682.31, 728.06, 648.85, 1958.55],
    [1627.32, 1308.74, 1024.1, 1185.23, 0.0, 461.71, 523.01, 823.46, 657.73, 790.61, 896.08, 1043.32, 1444.05, 501.7, 1143.47, 803.04],
    [2059.32, 1718.11, 994.84, 1617.22, 461.71, 0.0, 932.38, 361.76, 661.35, 1199.97, 1305.45, 1475.32, 1876.05, 889.17, 1575.47, 341.33],
    [1864.63, 1083.16, 501.09, 1708.24, 523.01, 932.38, 0.0, 843.47, 1128.4, 752.95, 538.45, 1566.34, 1337.29, 1024.72, 1666.49, 1080.58],
    [2421.07, 1850.29, 633.08, 1978.98, 823.46, 361.76, 843.47, 0.0, 1023.1, 790.61, 1305.58, 1837.08, 2104.42, 1250.92, 1937.22, 237.11],
    [1397.97, 1550.93, 1629.49, 955.87, 657.73, 661.35, 1128.4, 1023.1, 0.0, 1395.99, 1501.47, 813.97, 1214.7, 227.82, 914.12, 1002.68],
    [1485.43, 703.96, 1254.04, 1640.4, 790.61, 1199.97, 752.95, 790.61, 1395.99, 0.0, 395.9, 1457.65, 958.09, 1292.31, 1934.08, 1541.3],
    [1576.9, 795.43, 963.2, 1731.87, 896.08, 1305.45, 538.45, 1305.58, 1501.47, 395.9, 0.0, 1549.12, 1049.55, 1397.78, 2039.56, 1542.7],
    [910.34, 1105.18, 2067.43, 551.29, 1043.32, 1475.32, 1566.34, 1837.08, 813.97, 1457.65, 1549.12, 0.0, 768.95, 586.15, 892.67, 1816.65],
    [527.34, 605.62, 1762.04, 682.31, 1444.05, 1876.05, 1337.29, 2104.42, 1214.7, 958.09, 1049.55, 768.95, 0.0, 986.88, 1183.34, 2217.38],
    [1170.15, 1323.11, 1525.8, 728.06, 501.7, 889.17, 1024.72, 1250.92, 227.82, 1292.31, 1397.78, 586.15, 986.88, 0.0, 686.3, 1230.49],
    [1090.95, 1788.96, 2167.57, 648.85, 1143.47, 1575.47, 1666.49, 1937.22, 914.12, 1934.08, 2039.56, 892.67, 1183.34, 686.3, 0.0, 1916.8],
    [2400.65, 2059.44, 870.2, 1958.55, 803.04, 341.33, 1080.58, 237.11, 1002.68, 1541.3, 1542.7, 1816.65, 2217.38, 1230.49, 1916.8, 0.0]
])

DEMAND = np.array([0, -8, 0, -23, 42, 45, 47, 41, 5, -111, -56, -16, -18, -6, 6, -4])
NUM_VEHICLES = 3
MAX_CAPACITY = 20

class Solution:
    def __init__(self, routes=None):
        self.routes = routes if routes else [[] for _ in range(NUM_VEHICLES)]
        self.fitness = float('inf')

    def evaluate(self):
        self.fitness = 0
        supply_left = DEMAND.copy()
        for route in self.routes:
            vehicle_load = 0
            curr = 0
            visited_edges = set()

            for node in route:
                edge = (min(curr, node), max(curr, node))
                if edge in visited_edges:
                    self.fitness += 300
                visited_edges.add(edge)

                self.fitness += DISTANCE_MATRIX[curr][node]
                d = supply_left[node]

                if d > 0:
                    deliver = min(vehicle_load, d)
                    supply_left[node] -= deliver
                    vehicle_load -= deliver
                    needs = supply_left[node]

                    while needs > 0:
                        # 若车上还有，先继续找最近的缺车点补
                        while vehicle_load > 0:
                            targets = [i for i in range(len(DEMAND)) if supply_left[i] > 0 and i != node]
                            if not targets:
                                break
                            target = min(targets, key=lambda i: DISTANCE_MATRIX[node][i])
                            edge = (min(node, target), max(node, target))
                            if edge in visited_edges:
                                self.fitness += 300
                            visited_edges.add(edge)
                            self.fitness += DISTANCE_MATRIX[node][target]
                            subdeliver = min(vehicle_load, supply_left[target])
                            supply_left[target] -= subdeliver
                            vehicle_load -= subdeliver
                            node = target

                        # 从其它余车点调拨车补 supply_left[node]
                        options = [i for i in range(len(DEMAND)) if supply_left[i] < 0 and i != node]
                        if not options:
                            break
                        src = min(options, key=lambda i: DISTANCE_MATRIX[node][i])
                        edge = (min(node, src), max(node, src))
                        if edge in visited_edges:
                            self.fitness += 300
                        visited_edges.add(edge)
                        trip = DISTANCE_MATRIX[node][src] + DISTANCE_MATRIX[src][node]
                        self.fitness += trip
                        move = min(-supply_left[src], needs, MAX_CAPACITY)
                        supply_left[src] += move
                        supply_left[node] -= move
                        needs -= move

                    curr = node

                elif d < 0:
                    pickup = min(MAX_CAPACITY - vehicle_load, -d)
                    supply_left[node] += pickup
                    vehicle_load += pickup
                    curr = node
                else:
                    curr = node

            # 回中心前清载
            while vehicle_load > 0:
                options = [i for i in range(len(DEMAND)) if supply_left[i] > 0 and i != curr]
                if not options:
                    break
                nearest = min(options, key=lambda i: DISTANCE_MATRIX[curr][i])
                edge = (min(curr, nearest), max(curr, nearest))
                if edge in visited_edges:
                    self.fitness += 300
                visited_edges.add(edge)
                travel = DISTANCE_MATRIX[curr][nearest]
                self.fitness += travel
                deliver = min(vehicle_load, supply_left[nearest])
                vehicle_load -= deliver
                supply_left[nearest] -= deliver
                curr = nearest

            edge = (min(curr, 0), max(curr, 0))
            if edge in visited_edges:
                self.fitness += 300
            visited_edges.add(edge)
            self.fitness += DISTANCE_MATRIX[curr][0]

def generate_initial_solution():
    tasks = [i for i in range(1, len(NODES)) if DEMAND[i] != 0]
    np.random.shuffle(tasks)
    split = np.array_split(tasks, NUM_VEHICLES)
    return Solution([list(x) for x in split])

def artificial_bee_colony(iters=100, pop_size=10):
    pop = [generate_initial_solution() for _ in range(pop_size)]
    for sol in pop:
        sol.evaluate()
    best = min(pop, key=lambda s: s.fitness)

    for it in range(iters):
        for i in range(pop_size):
            neighbor = Solution([r[:] for r in pop[i].routes])
            k = np.random.randint(NUM_VEHICLES)
            if len(neighbor.routes[k]) >= 2:
                a, b = np.random.choice(len(neighbor.routes[k]), 2, replace=False)
                neighbor.routes[k][a], neighbor.routes[k][b] = neighbor.routes[k][b], neighbor.routes[k][a]
            neighbor.evaluate()
            if neighbor.fitness < pop[i].fitness:
                pop[i] = neighbor
                if neighbor.fitness < best.fitness:
                    best = neighbor
        print("第 {} 代最优值: {:.2f}".format(it+1, best.fitness))
    return best

def visualize_routes(solution):
    G = nx.Graph()
    for i in range(len(NODES)):
        G.add_node(i, label=NODES[i])
    pos = nx.spring_layout(G, seed=42)
    color_map = ['red', 'blue', 'green']
    plt.figure(figsize=(10, 8))
    nx.draw_networkx_nodes(G, pos, node_size=600, node_color='lightyellow')
    nx.draw_networkx_labels(G, pos, labels={i: NODES[i] for i in range(len(NODES))}, font_size=10)
    for i, route in enumerate(solution.routes):
        path = [0] + route + [0]
        edges = [(path[j], path[j+1]) for j in range(len(path)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=edges, width=2, edge_color=color_map[i])
    plt.title('调度路径可视化')
    plt.axis('off')
    plt.show()

if __name__ == "__main__":
    best = artificial_bee_colony()
    for i, route in enumerate(best.routes):
        print(f"🚗 调度车 {i+1}: {' -> '.join([NODES[x] for x in [0]+route+[0]])}")
    visualize_routes(best)
# -------------------- 详细路径与装卸记录 --------------------
for i, route in enumerate(best.routes):
    print(f"\n🚗 调度车 {i+1} 路径:")
    vehicle_load = 0
    curr = 0
    for node in route:
        d = DEMAND[node]
        print(f"  到达 {NODES[node]}：", end="")
        if d > 0:
            deliver = min(vehicle_load, d)
            print(f"尝试投放 {d} 辆，实际投放 {deliver} 辆，载荷: {vehicle_load} → {vehicle_load - deliver}")
            vehicle_load -= deliver
        elif d < 0:
            pickup = min(MAX_CAPACITY - vehicle_load, -d)
            print(f"尝试取出 {-d} 辆，实际取出 {pickup} 辆，载荷: {vehicle_load} → {vehicle_load + pickup}")
            vehicle_load += pickup
        else:
            print("无装卸任务")
        curr = node
    print(f"  ↩ 返回 {NODES[0]}，返回时载荷: {vehicle_load} 辆")

# -------------------- 满足率计算 --------------------
fulfilled = np.zeros_like(DEMAND)
for route in best.routes:
    vehicle_load = 0
    curr = 0
    for node in route:
        d = DEMAND[node]
        if d > 0:
            deliver = min(vehicle_load, d)
            fulfilled[node] += deliver
            extra = d - deliver
            fulfilled[node] += extra
            vehicle_load -= deliver
        elif d < 0:
            pickup = min(MAX_CAPACITY - vehicle_load, -d)
            fulfilled[node] += pickup
            extra = -d - pickup
            fulfilled[node] += extra
            vehicle_load += pickup
        curr = node

total_demand = np.sum(np.abs(DEMAND[1:]))
total_fulfilled = np.sum(np.abs(fulfilled[1:]))
rate = total_fulfilled / total_demand * 100
print(f"\n✅ 需求满足率: {rate:.2f}%")

