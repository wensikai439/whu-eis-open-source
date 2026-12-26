import pandas as pd
import matplotlib
import io
matplotlib.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体显示中文
matplotlib.rcParams['axes.unicode_minus'] = False    # 正确显示负号
# ========== 内嵌数据 ==========
supply_csv = '时间段,东门,南门,北门,一食堂,二食堂,三食堂,梅园1栋,菊园1栋,教学2楼,教学4楼,计算机学院,工程中心,网球场,体育馆,校医院\n7点-8点,8,0,23,-42,-45,-47,-41,-5,111,56,16,18,6,-6,4\n11点-12点,-14,7,8,40,90,75,32,4,-113,1,-17,-27,-8,1,1\n22点-23点,-66,-24,6,56,20,40,94,33,-62,-29,-19,-22,-5,2,-1'
dist_csv = 'index,Unnamed: 0,运维中心,体育馆,北门,计算机学院,网球场,菊园1栋,一食堂,二食堂,校医院,梅园1栋,三食堂,南门,教学4楼,教学2楼,东门,工程中心\n0,运维中心,0.0,1090.95,589.92,910.34,1170.15,1397.97,1627.32,2059.32,2400.65,2421.07,1864.63,2289.38,1576.9,1485.43,1132.96,527.34\n1,体育馆,1090.95,0.0,648.85,892.67,686.3,914.12,1143.47,1575.47,1916.8,1937.22,1666.49,2167.57,2039.56,1934.08,1788.96,1183.34\n2,北门,589.92,648.85,0.0,551.29,728.06,955.87,1185.23,1617.22,1958.55,1978.98,1708.24,2209.33,1731.87,1640.4,1287.93,682.31\n3,计算机学院,910.34,892.67,551.29,0.0,586.15,813.97,1043.32,1475.32,1816.65,1837.08,1566.34,2067.43,1549.12,1457.65,1105.18,768.95\n4,网球场,1170.15,686.3,728.06,586.15,0.0,227.82,501.7,889.17,1230.49,1250.92,1024.72,1525.8,1397.78,1292.31,1323.11,986.88\n5,菊园1栋,1397.97,914.12,955.87,813.97,227.82,0.0,657.73,661.35,1002.68,1023.1,1128.4,1629.49,1501.47,1395.99,1550.93,1214.7\n6,一食堂,1627.32,1143.47,1185.23,1043.32,501.7,657.73,0.0,461.71,803.04,823.46,523.01,1024.1,896.08,790.61,1308.74,1444.05\n7,二食堂,2059.32,1575.47,1617.22,1475.32,889.17,661.35,461.71,0.0,341.33,361.76,932.38,994.84,1305.45,1199.97,1718.11,1876.05\n8,校医院,2400.65,1916.8,1958.55,1816.65,1230.49,1002.68,803.04,341.33,0.0,237.11,1080.58,870.2,1542.7,1541.3,2059.44,2217.38\n9,梅园1栋,2421.07,1937.22,1978.98,1837.08,1250.92,1023.1,823.46,361.76,237.11,0.0,843.47,633.08,1305.58,1561.73,1850.29,2104.42\n10,三食堂,1864.63,1666.49,1708.24,1566.34,1024.72,1128.4,523.01,932.38,1080.58,843.47,0.0,501.09,538.45,752.95,1083.16,1337.29\n11,南门,2289.38,2167.57,2209.33,2067.43,1525.8,1629.49,1024.1,994.84,870.2,633.08,501.09,0.0,963.2,1254.04,1507.91,1762.04\n12,教学4楼,1576.9,2039.56,1731.87,1549.12,1397.78,1501.47,896.08,1305.45,1542.7,1305.58,538.45,963.2,0.0,395.9,795.43,1049.55\n13,教学2楼,1485.43,1934.08,1640.4,1457.65,1292.31,1395.99,790.61,1199.97,1541.3,1561.73,752.95,1254.04,395.9,0.0,703.96,958.09\n14,东门,1132.96,1788.96,1287.93,1105.18,1323.11,1550.93,1308.74,1718.11,2059.44,1850.29,1083.16,1507.91,795.43,703.96,0.0,605.62\n15,工程中心,527.34,1183.34,682.31,768.95,986.88,1214.7,1444.05,1876.05,2217.38,2104.42,1337.29,1762.04,1049.55,958.09,605.62,0.0'

# ========== 数据读取 ==========
supply_demand_df = pd.read_csv(io.StringIO(supply_csv))
dist_df = pd.read_csv(io.StringIO(dist_csv)).set_index("Unnamed: 0")

# ========== 调度算法 ==========
def simulate_dispatch(supply_demand_df, dist_df, vehicle_capacity=20, num_vehicles=3, max_rounds=5):
    results = []

    for time_slot in supply_demand_df["时间段"].unique():
        time_row = supply_demand_df[supply_demand_df["时间段"] == time_slot].drop(columns="时间段").T
        time_row.columns = ["supply_demand"]
        time_row["point"] = time_row.index

        supply_pool = time_row[time_row["supply_demand"] > 0]["supply_demand"].to_dict()
        demand_pool = time_row[time_row["supply_demand"] < 0]["supply_demand"].abs().to_dict()

        if not supply_pool or not demand_pool:
            continue

        total_dist = 0
        total_served = 0

        for _ in range(num_vehicles):
            rounds = 0
            while rounds < max_rounds and any(supply_pool.values()) and any(demand_pool.values()):
                carried = 0
                curr = "运维中心"

                while carried < vehicle_capacity:
                    available = {k: v for k, v in supply_pool.items() if v > 0}
                    if not available: break
                    next_stop = min(available, key=lambda x: dist_df.loc[curr, x])
                    trip = min(vehicle_capacity - carried, supply_pool[next_stop])
                    carried += trip
                    total_dist += dist_df.loc[curr, next_stop]
                    curr = next_stop
                    supply_pool[next_stop] -= trip

                while carried > 0 and any(demand_pool.values()):
                    needs = {k: v for k, v in demand_pool.items() if v > 0}
                    if not needs: break
                    next_drop = min(needs, key=lambda x: dist_df.loc[curr, x])
                    trip = min(carried, demand_pool[next_drop])
                    carried -= trip
                    demand_pool[next_drop] -= trip
                    total_served += trip
                    total_dist += dist_df.loc[curr, next_drop]
                    curr = next_drop

                if curr != "运维中心":
                    total_dist += dist_df.loc[curr, "运维中心"]
                rounds += 1

        total_demand = sum(time_row[time_row["supply_demand"] < 0]["supply_demand"].abs())
        results.append({
            "时间段": time_slot,
            "总需求": total_demand,
            "已完成配送": total_served,
            "满足率(%)": round(100 * total_served / total_demand, 2),
            "总里程(米)": round(total_dist, 2)
        })

    return pd.DataFrame(results)



result = simulate_dispatch(supply_demand_df, dist_df)
print(result)



import matplotlib.pyplot as plt

def visualize_routes(supply_demand_df, dist_df, vehicle_capacity=20, num_vehicles=3, max_rounds=5):
    time_row = supply_demand_df[supply_demand_df["时间段"] == "7点-8点"].drop(columns="时间段").T
    time_row.columns = ["supply_demand"]
    time_row["point"] = time_row.index

    supply_pool = time_row[time_row["supply_demand"] > 0]["supply_demand"].to_dict()
    demand_pool = time_row[time_row["supply_demand"] < 0]["supply_demand"].abs().to_dict()

    # 给每个点分配一个大致坐标（可自定义）
    node_positions = {name: (i % 6, -i // 6) for i, name in enumerate(dist_df.columns)}

    fig, ax = plt.subplots(figsize=(12, 6))
    colors = ['red', 'green', 'blue']

    for vehicle_id in range(num_vehicles):
        carried = 0
        curr = "运维中心"
        local_supply = supply_pool.copy()
        local_demand = demand_pool.copy()
        rounds = 0

        while rounds < max_rounds and any(local_supply.values()) and any(local_demand.values()):
            route = [curr]

            # 取车阶段
            while carried < vehicle_capacity:
                available = {k: v for k, v in local_supply.items() if v > 0}
                if not available: break
                next_stop = min(available, key=lambda x: dist_df.loc[curr, x])
                trip = min(vehicle_capacity - carried, local_supply[next_stop])
                carried += trip
                local_supply[next_stop] -= trip
                curr = next_stop
                route.append(curr)

            # 派车阶段
            while carried > 0 and any(local_demand.values()):
                needs = {k: v for k, v in local_demand.items() if v > 0}
                if not needs: break
                next_drop = min(needs, key=lambda x: dist_df.loc[curr, x])
                trip = min(carried, local_demand[next_drop])
                carried -= trip
                local_demand[next_drop] -= trip
                curr = next_drop
                route.append(curr)

            # 回运维中心
            if curr != "运维中心":
                route.append("运维中心")

            # 画路线
            for i in range(len(route) - 1):
                x1, y1 = node_positions[route[i]]
                x2, y2 = node_positions[route[i+1]]
                ax.plot([x1, x2], [y1, y2], marker='o', color=colors[vehicle_id], linewidth=2, label=f"车辆 {vehicle_id+1}" if i == 0 else "")

            rounds += 1

    # 节点标注
    for name, (x, y) in node_positions.items():
        ax.text(x, y, name, fontsize=9, ha='center', va='center', bbox=dict(boxstyle='round,pad=0.3', fc='white', ec='gray'))

    ax.set_title("7点-8点 三辆调度车路径可视化")
    ax.axis("off")
    ax.legend()
    plt.tight_layout()
    plt.show()

# 调用可视化函数
visualize_routes(supply_demand_df, dist_df)


import matplotlib.pyplot as plt

def visualize_routes_separately(supply_demand_df, dist_df, vehicle_capacity=20, num_vehicles=3, max_rounds=5):
    time_row = supply_demand_df[supply_demand_df["时间段"] == "7点-8点"].drop(columns="时间段").T
    time_row.columns = ["supply_demand"]
    time_row["point"] = time_row.index

    supply_pool = time_row[time_row["supply_demand"] > 0]["supply_demand"].to_dict()
    demand_pool = time_row[time_row["supply_demand"] < 0]["supply_demand"].abs().to_dict()

    # 给每个点分配大致坐标（可自定义为地图）
    node_positions = {name: (i % 6, -i // 6) for i, name in enumerate(dist_df.columns)}

    colors = ['red', 'green', 'blue']

    for vehicle_id in range(num_vehicles):
        carried = 0
        curr = "运维中心"
        local_supply = supply_pool.copy()
        local_demand = demand_pool.copy()
        rounds = 0

        fig, ax = plt.subplots(figsize=(10, 6))
        route_count = 0

        while rounds < max_rounds and any(local_supply.values()) and any(local_demand.values()):
            route = [curr]

            # 取车
            while carried < vehicle_capacity:
                available = {k: v for k, v in local_supply.items() if v > 0}
                if not available: break
                next_stop = min(available, key=lambda x: dist_df.loc[curr, x])
                trip = min(vehicle_capacity - carried, local_supply[next_stop])
                carried += trip
                local_supply[next_stop] -= trip
                curr = next_stop
                route.append(curr)

            # 送车
            while carried > 0 and any(local_demand.values()):
                needs = {k: v for k, v in local_demand.items() if v > 0}
                if not needs: break
                next_drop = min(needs, key=lambda x: dist_df.loc[curr, x])
                trip = min(carried, local_demand[next_drop])
                carried -= trip
                local_demand[next_drop] -= trip
                curr = next_drop
                route.append(curr)

            # 回运维中心
            if curr != "运维中心":
                route.append("运维中心")

            # 绘制路径
            for i in range(len(route) - 1):
                x1, y1 = node_positions[route[i]]
                x2, y2 = node_positions[route[i+1]]
                ax.plot([x1, x2], [y1, y2], marker='o', color=colors[vehicle_id], linewidth=2)

            route_count += 1
            rounds += 1

        # 绘制节点标签
        for name, (x, y) in node_positions.items():
            ax.text(x, y, name, fontsize=9, ha='center', va='center', bbox=dict(boxstyle='round,pad=0.3', fc='white', ec='gray'))

        ax.set_title(f"🚚 调度车 {vehicle_id + 1} 路线图（共运行 {route_count} 轮）", fontsize=14)
        ax.axis("off")
        plt.tight_layout()
        plt.show()

# 调用
visualize_routes_separately(supply_demand_df, dist_df)
