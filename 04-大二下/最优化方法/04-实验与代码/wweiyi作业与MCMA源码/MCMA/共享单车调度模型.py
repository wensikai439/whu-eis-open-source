
# -*- coding: utf-8 -*-
"""
共享单车调度模型 - Pyomo实现（问题二）
作者：ChatGPT 整理
依赖：pip install pyomo
"""

import pandas as pd
import pyomo.environ as pyo

# ---------- 参数导入 ----------
# 加载供需表和距离矩阵（请替换为你自己的文件路径）
supply_df = pd.read_excel("供需表.xlsx", index_col=0)
distance_df = pd.read_excel("重排后矩阵.xlsx", index_col=0)

# 节点重命名为 c0 ~ c15
rename_dict = dict(zip(supply_df.index, [f"c{i}" for i in range(len(supply_df))]))
supply_df.rename(index=rename_dict, inplace=True)
distance_df.rename(index=rename_dict, columns=rename_dict, inplace=True)

nodes = list(distance_df.index)

# 选定时间段列
target_period = supply_df.columns[0]
supply_vector = supply_df.loc[nodes, target_period].to_dict()
supply_vector["c0"] = 0  # 运维中心无供需

# 距离字典
dist_dict = {(i, j): distance_df.loc[i, j] for i in nodes for j in nodes}

# ---------- 模型构建 ----------
model = pyo.ConcreteModel()
model.Nodes = pyo.Set(initialize=nodes)
model.K = pyo.RangeSet(1, 3)
model.d = pyo.Param(model.Nodes, model.Nodes, initialize=dist_dict)
model.s = pyo.Param(model.Nodes, initialize=supply_vector)

Q = 20
model.x = pyo.Var(model.Nodes, model.Nodes, model.K, domain=pyo.Binary)
model.q = pyo.Var(model.Nodes, model.K, domain=pyo.NonNegativeReals, bounds=(0, Q))
model.y = pyo.Var(model.Nodes, model.K, domain=pyo.Reals)

def obj_rule(m):
    unmet = sum(abs(m.s[i] - sum(m.y[i, k] for k in m.K)) for i in m.Nodes if i != "c0")
    dist = sum(m.d[i, j] * m.x[i, j, k] for i in m.Nodes for j in m.Nodes for k in m.K)
    return unmet + 0.001 * dist
model.obj = pyo.Objective(rule=obj_rule)

def start_c0_rule(m, k):
    return sum(m.x["c0", j, k] for j in m.Nodes if j != "c0") == 1
model.start_c0 = pyo.Constraint(model.K, rule=start_c0_rule)

def return_c0_rule(m, k):
    return sum(m.x[i, "c0", k] for i in m.Nodes if i != "c0") == 1
model.return_c0 = pyo.Constraint(model.K, rule=return_c0_rule)

# ---------- 求解 ----------
solver = pyo.SolverFactory("highs")
results = solver.solve(model)

# ---------- 输出路径 ----------
for k in model.K:
    route = ["c0"]
    current = "c0"
    while True:
        next_nodes = [j for j in nodes if pyo.value(model.x[current, j, k]) > 0.5]
        if not next_nodes:
            break
        next_node = next_nodes[0]
        route.append(next_node)
        current = next_node
        if current == "c0":
            break
    print(f"🚗 调度车 {k} 路径: " + " -> ".join(route))
