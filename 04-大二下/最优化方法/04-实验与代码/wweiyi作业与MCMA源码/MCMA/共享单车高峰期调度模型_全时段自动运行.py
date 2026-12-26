import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

# ===== 路径图加载与最短路径矩阵 =====
path_df = pd.read_excel("路径图.xlsx")
G = nx.Graph()
for _, row in path_df.iterrows():
    if pd.notna(row["出发点"]) and pd.notna(row["终点"]) and pd.notna(row["距离"]):
        G.add_edge(row["出发点"].strip(), row["终点"].strip(), weight=row["距离"])

nodes = sorted(G.nodes)
shortest_paths = dict(nx.floyd_warshall(G, weight='weight'))
distance_df = pd.DataFrame(index=nodes, columns=nodes, dtype=float)
for i in nodes:
    for j in nodes:
        distance_df.loc[i, j] = shortest_paths[i][j]

# ===== 调度点及需求定义 =====
dispatch_nodes = ['P1', 'P14', 'P11', 'P2', 'P6', 'P7', 'P10', 'P9',
                  'P5', 'P13', 'P12', 'P3', 'P15', 'P4', 'P1', 'P8']
distance_matrix = distance_df.loc[dispatch_nodes, dispatch_nodes].values.astype(int)

# 三段高峰调度需求（编号顺序）
all_period_demands = {
    '早高峰': [0, -7, 5, -44, 21, 80, 8, 0, 0, -71, -44, -25, 2, -6, 3, -4],
    '午高峰': [0, 9, -8, -2, -18, -116, -10, 0, 0, 120, -3, 23, 38, 7, -1, 0],
    '晚高峰': [0, -3, 15, 40, -5, -20, -1, 0, 0, -73, 2, 0, -14, 6, 20, -3],
}

# ===== 调度求解函数（兼容CVRP，移除拆分） =====
def solve_and_plot(demands, period_name):
    manager = pywrapcp.RoutingIndexManager(len(dispatch_nodes), 3, 0)
    routing = pywrapcp.RoutingModel(manager)

    def distance_cb(from_idx, to_idx):
        return int(distance_matrix[manager.IndexToNode(from_idx)][manager.IndexToNode(to_idx)])
    dist_idx = routing.RegisterTransitCallback(distance_cb)
    routing.SetArcCostEvaluatorOfAllVehicles(dist_idx)

    def demand_cb(from_idx):
        return demands[manager.IndexToNode(from_idx)]
    demand_idx = routing.RegisterUnaryTransitCallback(demand_cb)
    routing.AddDimensionWithVehicleCapacity(demand_idx, 0, [20]*3, True, "Capacity")

    # 🚫 删除了 SetAllowSplits()

    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    solution = routing.SolveWithParameters(params)

    if not solution:
        print(f"❌ [{period_name}] 无可行解")
        return []

    routes = []
    for v in range(3):
        idx = routing.Start(v)
        route, load = [], 0
        while not routing.IsEnd(idx):
            nid = manager.IndexToNode(idx)
            demand = demands[nid]
            load += demand
            route.append((dispatch_nodes[nid], demand, load))
            idx = solution.Value(routing.NextVar(idx))
        route.append((dispatch_nodes[manager.IndexToNode(idx)], 0, load))
        routes.append(route)

    print(f"\n📦 [{period_name}] 调度路径:")
    for i, r in enumerate(routes):
        path_str = " → ".join([f"{n}(需{d})" for n, d, _ in r])
        print(f"🚚 车辆 {i+1}: {path_str}")

    # 可视化路径图
    pos = nx.spring_layout(G, seed=42)
    plt.figure(figsize=(10, 7))
    nx.draw(G, pos, with_labels=True, node_color='lightgray')
    colors = ['r', 'g', 'b']
    for i, route in enumerate(routes):
        path_edges = [(route[j][0], route[j+1][0]) for j in range(len(route)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color=colors[i], width=2)
        nx.draw_networkx_nodes(G, pos, nodelist=[n for n, _, _ in route], node_color=colors[i])
    plt.title(f"{period_name} 调度路径图")
    plt.axis('off')
    plt.show()

# ===== 主程序：依次运行三段高峰 =====
for period, demands in all_period_demands.items():
    solve_and_plot(demands, period)
