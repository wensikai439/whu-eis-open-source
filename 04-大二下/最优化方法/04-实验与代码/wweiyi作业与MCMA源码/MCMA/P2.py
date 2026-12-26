# -*- coding: utf-8 -*-
"""
Unpaired VRPPD 数学模型 Pyomo 实现示例
根据模型(4.1)-(4.9)建立变量、约束和目标函数
请根据实际数据替换集合和参数的初始化部分
"""
import pyomo.environ as pyo

# -------------------- 1. 创建模型 --------------------
model = pyo.ConcreteModel()

# -------------------- 2. 定义集合 --------------------
# C: 客户总集合（包含仓库W和经销商D）
# W: 仓库集合；D: 经销商集合；P: 场站集合；V: 车辆集合
# TODO: 在此处用实际列表替换以下示例
C_list = ['c1', 'c2', 'c3', 'c4']        # 所有客户节点标识
W_list = ['c1']                          # 仓库节点
D_list = ['c2', 'c3', 'c4']              # 经销商节点
P_list = ['c1']                          # 场站节点（通常为仓库或特定起点）
V_list = ['v1', 'v2']                    # 可用车辆标识

model.C = pyo.Set(initialize=C_list)
model.W = pyo.Set(initialize=W_list)
model.D = pyo.Set(initialize=D_list)
model.P = pyo.Set(initialize=P_list)
model.V = pyo.Set(initialize=V_list)

# -------------------- 3. 定义参数 --------------------
# q: 客户需求量（仓库需求为负表示车辆装载；经销商需求为正表示取货）
q_dict = {'c1': -50, 'c2': 20, 'c3': 15, 'c4': 15}
model.q = pyo.Param(model.C, initialize=q_dict)

# 车辆最大载荷 q_max
q_max = 50
model.q_max = q_max

# 单位里程运输成本 w1，每辆车固定运营成本 w2
w1 = 1.0  # 单位距离成本
w2 = 100  # 每辆车启动车辆运营成本
model.w1 = w1
model.w2 = w2

# 距离参数 dist[i,j]
# TODO: 用实际距离矩阵替换以下示例数据
dist_dict = {('c1','c2'): 10, ('c1','c3'): 20, ('c1','c4'): 15,
             ('c2','c1'): 10, ('c2','c3'): 25, ('c2','c4'): 30,
             ('c3','c1'): 20, ('c3','c2'): 25, ('c3','c4'): 18,
             ('c4','c1'): 15, ('c4','c2'): 30, ('c4','c3'): 18}
model.dist = pyo.Param(model.C, model.C, initialize=dist_dict, default=1e6)

# 最大行驶距离 wL（等同于司机时间限制）
wL = 100
model.wL = wL

# -------------------- 4. 定义变量 --------------------
# x[i,j,k] 表示车辆 k 从 i 访问后再访问 j（0-1 整数变量）
model.x = pyo.Var(model.C, model.C, model.V, domain=pyo.Binary)

# y[j,k]: 车辆 k 在访问完客户 j 后剩余载荷（连续变量）
model.y = pyo.Var(model.C, model.V, domain=pyo.NonNegativeReals)

# T[k]: 车辆 k 的行驶总距离（连续变量）
model.T = pyo.Var(model.V, domain=pyo.NonNegativeReals)

# -------------------- 5. 定义目标函数 --------------------
def obj_rule(m):
    # 目标：最小化总运营成本 = 单位里程成本 * 距离 + 每车固定成本
    return sum(m.w1 * m.T[k] + m.w2 for k in m.V)
model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

# -------------------- 6. 添加约束 --------------------
# (4.2) 每个经销商点仅被一辆车访问一次
def demand_visit_rule(m, i):
    return sum(m.x[i, j, k] for j in m.C for k in m.V) == 1
model.demand_visit = pyo.Constraint(model.D, rule=demand_visit_rule)

# (4.3) 每辆车需从一个场站出发一次
def depart_once_rule(m, k):
    return sum(m.x[p, j, k] for p in m.P for j in m.C) == 1
model.depart_once = pyo.Constraint(model.V, rule=depart_once_rule)

# (4.4) 每个仓库至少被访问一次
def warehouse_visit_rule(m, i):
    return sum(m.x[i, j, k] for j in m.C for k in m.V) >= 1
model.warehouse_visit = pyo.Constraint(model.W, rule=warehouse_visit_rule)

# (4.5) 每辆车需回到场站闭合路径
def return_station_rule(m, k, p):
    return sum(m.x[i, p, k] for i in m.C) == 1
model.return_station = pyo.Constraint(model.V, model.P, rule=return_station_rule)

# (4.6) 载货流动平衡约束，用大 M 线性化
M = q_max + sum(abs(v) for v in q_dict.values())
def flow_lb_rule(m, i, j, k):
    # 当 x[i,j,k]=1 时：y[j,k] >= y[i,k] + q[j]
    return m.y[j, k] >= m.y[i, k] + m.q[j] - M*(1 - m.x[i, j, k])
model.flow_lb = pyo.Constraint(model.C, model.C, model.V, rule=flow_lb_rule)

def flow_ub_rule(m, i, j, k):
    # 当 x[i,j,k]=1 时：y[j,k] <= y[i,k] + q[j]
    return m.y[j, k] <= m.y[i, k] + m.q[j] + M*(1 - m.x[i, j, k])
model.flow_ub = pyo.Constraint(model.C, model.C, model.V, rule=flow_ub_rule)

# (4.7) 车辆载重约束
def capacity_rule(m, k):
    return sum(m.q[i] * m.x[i, j, k] for i in m.C for j in m.C) <= m.q_max
model.capacity = pyo.Constraint(model.V, rule=capacity_rule)

# (4.8) 行驶距离上限约束
def distance_limit_rule(m, k):
    return m.T[k] <= m.wL
model.distance_limit = pyo.Constraint(model.V, rule=distance_limit_rule)

# (4.?) 计算每辆车的总行驶距离
def distance_calc_rule(m, k):
    return m.T[k] == sum(m.dist[i, j] * m.x[i, j, k] for i in m.C for j in m.C)
model.distance_calc = pyo.Constraint(model.V, rule=distance_calc_rule)

# -------------------- 7. 求解模型 --------------------
# solver = pyo.SolverFactory('gurobi')
solver = pyo.SolverFactory('highs')  # 若无 Gurobi，可改为 GLPK
result = solver.solve(model, tee=True)

# 打印结果
for k in model.V:
    print(f"车辆 {k} 总行驶距离: {pyo.value(model.T[k])}")
    # 输出车辆路线和载货量
    for i in model.C:
        for j in model.C:
            if pyo.value(model.x[i, j, k]) > 0.5:
                print(f"  从 {i} -> {j}, 访问后剩余载荷: {pyo.value(model.y[j, k])}")
