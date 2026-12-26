import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体显示中文
matplotlib.rcParams['axes.unicode_minus'] = False    # 正确显示负号

NODES = [
    "运维中心", "东门", "南门", "北门", "一食堂", "二食堂", "三食堂",
    "梅苑1栋", "菊苑1栋", "教学2楼", "教学4楼", "计算机学院",
    "工程中心", "网球场", "体育馆", "校医院"
]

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
DEMAND = np.array([0,66,24,-6,-56,-20,-40,-94,-33,62,29,19,22,5,-2,1])
NUM_VEHICLES = 3
MAX_CAPACITY = 20

class Vehicle:
    def __init__(self):
        self.route = [0]
        self.load = 0
        self.pos = 0
        self.total_distance = 0

    def move_to(self, node):
        d = DISTANCE_MATRIX[self.pos][node]
        self.total_distance += d
        self.route.append(node)
        self.pos = node
        return d

def dispatch():
    remaining = DEMAND.copy()
    vehicles = [Vehicle() for _ in range(NUM_VEHICLES)]

    for r in range(100):
        progress = False
        for i, v in enumerate(vehicles):
            if v.load > 0:
                targets = [j for j in range(1, len(NODES)) if remaining[j] > 0]
                if not targets:
                    continue
                tgt = min(targets, key=lambda j: DISTANCE_MATRIX[v.pos][j])
                deliver = min(v.load, remaining[tgt])
                v.move_to(tgt)
                v.load -= deliver
                remaining[tgt] -= deliver
                print(f"🚗 车辆{i+1} 到达 {NODES[tgt]}：投放 {deliver} 辆，剩余载荷 {v.load}")
                progress = True
            else:
                sources = [j for j in range(1, len(NODES)) if remaining[j] < 0]
                if not sources:
                    continue
                src = min(sources, key=lambda j: DISTANCE_MATRIX[v.pos][j])
                pickup = min(-remaining[src], MAX_CAPACITY)
                v.move_to(src)
                v.load += pickup
                remaining[src] += pickup
                print(f"🚗 车辆{i+1} 到达 {NODES[src]}：取出 {pickup} 辆，当前载荷 {v.load}")
                progress = True

        if not progress or np.all(remaining == 0):
            break

    for v in vehicles:
        v.move_to(0)

    return vehicles, remaining

def visualize(vehicles):
    G = nx.Graph()
    for i in range(len(NODES)):
        G.add_node(i, label=NODES[i])
    pos = nx.spring_layout(G, seed=42)
    color_map = ['red', 'blue', 'green']
    plt.figure(figsize=(10, 8))
    nx.draw_networkx_nodes(G, pos, node_size=600, node_color='lightyellow')
    nx.draw_networkx_labels(G, pos, labels={i: NODES[i] for i in range(len(NODES))}, font_size=10)
    for i, v in enumerate(vehicles):
        edges = [(v.route[j], v.route[j+1]) for j in range(len(v.route)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=edges, width=2, edge_color=color_map[i])
    plt.title("调度路径可视化")
    plt.axis("off")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    vehicles, remaining = dispatch()

    print("🚗 各车调度路径概览：")
    for i, v in enumerate(vehicles):
        print(f"🚗 调度车 {i+1}: " + " -> ".join([NODES[n] for n in v.route]))

    print("🚗 各车调度路径详情：")
    rem = DEMAND.copy()
    for i, v in enumerate(vehicles):
        print(f"🚗 调度车 {i+1} 路径:")
        load = 0
        for j in range(1, len(v.route)):
            prev = v.route[j-1]
            node = v.route[j]
            print(f"  到达 {NODES[node]}：", end="")
            if rem[node] < 0:
                pickup = min(MAX_CAPACITY - load, -rem[node])
                print(f"尝试取出 {-rem[node]} 辆，实际取出 {pickup} 辆，载荷: {load} → {load + pickup}")
                rem[node] += pickup
                load += pickup
            elif rem[node] > 0:
                deliver = min(load, rem[node])
                print(f"尝试投放 {rem[node]} 辆，实际投放 {deliver} 辆，载荷: {load} → {load - deliver}")
                rem[node] -= deliver
                load -= deliver
            else:
                print(f"无任务，载荷: {load} → {load}")
        print(f"  ↩ 返回 {NODES[0]}，返回时载荷: {load} 辆")

    unmet = np.sum(np.abs(rem[1:]))
    total = np.sum(np.abs(DEMAND[1:]))
    rate = 100 * (1 - unmet / total)
    print(f"✅ 需求满足率：{rate:.2f}%")

    visualize(vehicles)

