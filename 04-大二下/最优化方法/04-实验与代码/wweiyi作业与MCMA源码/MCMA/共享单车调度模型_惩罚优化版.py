
import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

# ===== 加载路径图并计算最短路径 =====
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

# ===== 调度点及三段高峰需求 =====
dispatch_nodes = ['P1', 'P14', 'P11', 'P2', 'P6', 'P7', 'P10', 'P9',
                  'P5', 'P13', 'P12', 'P3', 'P15', 'P4', 'P1', 'P8']
distance_matrix = distance_df.loc[dispatch_nodes, dispatch_nodes].values.astype(int)

all_period_demands = {
    '早高峰': [0, -7, 5, -44, 21, 80, 8, 0, 0, -71, -44, -25, 2, -6, 3, -4],
    '午高峰': [0, 9, -8, -2, -18, -116, -10, 0, 0, 120, -3, 23, 38, 7, -1, 0],
    '晚高峰': [0, -3, 15, 40, -5, -20, -1, 0, 0, -73, 2, 0, -14, 6, 20, -3],
}

# ===== 调度函数（带惩罚） =====
def solve_with_penalty(demands, period_name):
    manager = pywrapcp.RoutingIndexManager(len(dispatch_nodes), 5, 0)
    routing = pywrapcp.RoutingModel(manager)

    def distance_cb(from_idx, to_idx):
        return int(distance_matrix[manager.IndexToNode(from_idx)][manager.IndexToNode(to_idx)])
    dist_idx = routing.RegisterTransitCallback(distance_cb)
    routing.SetArcCostEvaluatorOfAllVehicles(dist_idx)

    def demand_cb(from_idx):
        return demands[manager.IndexToNode(from_idx)]
    demand_idx = routing.RegisterUnaryTransitCallback(demand_cb)
    routing.AddDimensionWithVehicleCapacity(demand_idx, 0, [40]*5, True, "Capacity")

    # 添加惩罚：未访问则惩罚 300 * 需求（仅对正需求点）
    for nid in range(len(dispatch_nodes)):
        demand = demands[nid]
        if demand > 0:
            routing.AddDisjunction([manager.NodeToIndex(nid)], demand * 300)

    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    solution = routing.SolveWithParameters(params)

    if not solution:
        print(f"❌ [{period_name}] 无可行解")
        return [], 0, 0

    routes = []
    visited_nodes = set()
    for v in range(5):
        idx = routing.Start(v)
        route = []
        while not routing.IsEnd(idx):
            nid = manager.IndexToNode(idx)
            visited_nodes.add(nid)
            route.append(dispatch_nodes[nid])
            idx = solution.Value(routing.NextVar(idx))
        route.append(dispatch_nodes[manager.IndexToNode(idx)])
        routes.append(route)

    # 统计未满足人数
    unmet = 0
    total = sum([d for d in demands if d > 0])
    for i in range(1, len(dispatch_nodes)):
        if demands[i] > 0 and manager.NodeToIndex(i) not in visited_nodes:
            unmet += demands[i]

    print(f"📊 [{period_name}] 骑不到车的人数: {unmet} / {total}  ({unmet/total:.2%})")
    for i, r in enumerate(routes):
        print(f"🚚 车辆{i+1}: " + " → ".join(r))

    # 可视化
    pos = nx.spring_layout(G, seed=42)
    plt.figure(figsize=(10, 7))
    nx.draw(G, pos, with_labels=True, node_color='lightgray')
    colors = ['r', 'g', 'b', 'c', 'm']
    for i, route in enumerate(routes):
        edges = [(route[j], route[j+1]) for j in range(len(route)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=edges, edge_color=colors[i], width=2)
        nx.draw_networkx_nodes(G, pos, nodelist=route, node_color=colors[i])
    plt.title(f"{period_name} 调度路径图（带惩罚）")
    plt.axis('off')
    plt.show()

# ===== 主程序：三个时间段调度 =====
for period, demands in all_period_demands.items():
    solve_with_penalty(demands, period)
