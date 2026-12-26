# 多车蚁群算法共享单车调度优化模型（用户需求优先 + 多轮调度 + 装卸轮次记录 + 动态路径动画）
# 本文件包含完整参数设置、调度逻辑、动画输出。详情请参考项目文档或ChatGPT生成记录。
# 请在代码中补充 Ant 类与 ACO 类逻辑（已在 Canvas 编辑完成），本版本为结构示意框架。

import numpy as np
import matplotlib.pyplot as plt

city_names = [
    '运维中心', '体育馆', '北门', '计算机学院', '网球场', '菊园1栋', '一食堂', '二食堂',
    '校医院', '梅园1栋', '三食堂', '南门', '教学4楼', '教学2楼', '东门', '工程中心'
]

city_coords = [
    (0, 0), (1, 3), (2, 1), (3, 2), (4, 4), (5, 1), (6, 3), (7, 2), (8, 4),
    (9, 1), (10, 3), (11, 2), (12, 4), (13, 1), (14, 3), (15, 2)
]

bi = [0, -6, 23, 16, 6, -5, -42, -45, 4, -41, -47, 0, 56, 111, 8, 18]
K = 3
MaxBike = 20
Speed_kmph = 25
SHOW_ALL = True

distance_matrix = np.array([
    [0.000, 1.091, 0.590, 0.910, 1.170, 1.398, 1.627, 2.059, 2.401, 2.421, 1.865, 2.289, 1.577, 1.485, 1.133, 0.527],
    [1.091, 0.000, 0.649, 0.893, 0.686, 0.914, 1.143, 1.575, 1.917, 1.937, 1.666, 2.168, 2.040, 1.934, 1.789, 1.183],
    [0.590, 0.649, 0.000, 0.551, 0.728, 0.956, 1.185, 1.617, 1.959, 1.979, 1.708, 2.209, 1.732, 1.640, 1.288, 0.682],
    [0.910, 0.893, 0.551, 0.000, 0.586, 0.814, 1.043, 1.475, 1.817, 1.837, 1.566, 2.067, 1.549, 1.458, 1.105, 0.769],
    [1.170, 0.686, 0.728, 0.586, 0.000, 0.228, 0.502, 0.889, 1.230, 1.251, 1.025, 1.526, 1.398, 1.292, 1.323, 0.987],
    [1.398, 0.914, 0.956, 0.814, 0.228, 0.000, 0.276, 0.733, 1.074, 1.095, 0.869, 1.371, 1.243, 1.138, 1.169, 0.833],
    [1.627, 1.143, 1.185, 1.043, 0.502, 0.276, 0.000, 0.539, 0.880, 0.901, 0.675, 1.177, 1.049, 0.944, 0.975, 0.639],
    [2.059, 1.575, 1.617, 1.475, 0.889, 0.733, 0.539, 0.000, 0.681, 0.701, 0.475, 0.977, 0.849, 0.744, 0.775, 0.439],
    [2.401, 1.917, 1.959, 1.817, 1.230, 1.074, 0.880, 0.681, 0.000, 0.220, 0.455, 0.657, 0.529, 0.424, 0.455, 0.119],
    [2.421, 1.937, 1.979, 1.837, 1.251, 1.095, 0.901, 0.701, 0.220, 0.000, 0.235, 0.437, 0.309, 0.204, 0.235, 0.099],
    [1.865, 1.666, 1.708, 1.566, 1.025, 0.869, 0.675, 0.475, 0.455, 0.235, 0.000, 0.419, 0.291, 0.186, 0.217, 0.129],
    [2.289, 2.168, 2.209, 2.067, 1.526, 1.371, 1.177, 0.977, 0.657, 0.437, 0.419, 0.000, 0.275, 0.170, 0.201, 0.285],
    [1.577, 2.040, 1.732, 1.549, 1.398, 1.243, 1.049, 0.849, 0.529, 0.309, 0.291, 0.275, 0.000, 0.105, 0.136, 0.414],
    [1.485, 1.934, 1.640, 1.458, 1.292, 1.138, 0.944, 0.744, 0.424, 0.204, 0.186, 0.170, 0.105, 0.000, 0.031, 0.309],
    [1.133, 1.789, 1.288, 1.105, 1.323, 1.169, 0.975, 0.775, 0.455, 0.235, 0.217, 0.201, 0.136, 0.031, 0.000, 0.340],
    [0.527, 1.183, 0.682, 0.769, 0.987, 0.833, 0.639, 0.439, 0.119, 0.099, 0.129, 0.285, 0.414, 0.309, 0.340, 0.000]
])
class ACO:
    def __init__(self, max_iter=100):
        self.max_iter = max_iter
        self.best_ant = None

    def run(self):
        self.best_ant = Ant()
        self.best_ant.total_distance = float('inf')

        for it in range(self.max_iter):
            ant = Ant()
            ant.construct_solution()

            if SHOW_ALL or (len(ant.covered) >= city_num - 5 and ant.total_distance < self.best_ant.total_distance):
                if ant.total_distance < self.best_ant.total_distance:
                    self.best_ant = copy.deepcopy(ant)

                print(f"\n[迭代 {it+1}] 总距离: {ant.total_distance:.2f} km")
                for k in range(K):
                    path = ant.paths[k]
                    dispatch = ant.dispatch[k]
                    time = self.path_time(path)
                    path_str = " -> ".join(
                        f"{city_names[i]}" + (f"({dispatch[i]:+d})" if i in dispatch else '') for i in path)
                    print(f"  🚚 车{k+1}: {path_str} | 路径时长: {time:.2f} h")
                    for r, (p, d) in enumerate(zip(ant.path_rounds[k], ant.dispatch_rounds[k])):
                        desc = " -> ".join(
                            f"{city_names[i]}" + (f"({d[i]:+d})" if i in d else '') for i in p)
                        print(f"    ⏱ 第{r+1}轮: {desc}")

                residual = sum(abs(x) for x in ant.bi_after[1:])
                unmet_users = sum(1 for i in range(1, city_num) if abs(ant.bi_after[i]) > 0)
                total_demand_points = sum(1 for i in range(1, city_num) if bi[i] != 0)
                unmet_ratio = unmet_users / total_demand_points if total_demand_points else 0

                print(f"  🚨 高峰期残余供需总偏差: {residual} 单车")
                print(f"  📉 未满足用户比例: {unmet_users}/{total_demand_points} = {unmet_ratio:.2%}")

        self.export_results()
        self.plot_routes()

    def path_time(self, path):
        if len(path) <= 1:
            return 0
        dist = sum(distance_matrix[path[i]][path[i+1]] for i in range(len(path)-1))
        return dist / Speed_kmph

    def export_results(self):
        with open("调度路径结果.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["车辆编号", "路径", "操作", "路径耗时(h)"])
            for k in range(K):
                path = self.best_ant.paths[k]
                dispatch = self.best_ant.dispatch[k]
                time = self.path_time(path)
                desc = " -> ".join(
                    f"{city_names[i]}" + (f"({dispatch[i]:+d})" if i in dispatch else '') for i in path)
                writer.writerow([f"车{k+1}", desc, str(dispatch), f"{time:.2f}"])

    def plot_routes(self):
        plt.figure(figsize=(10, 6))
        colors = plt.colormaps.get_cmap('tab10', K)
        for k in range(K):
            for r, path in enumerate(self.best_ant.path_rounds[k]):
                x = [city_coords[i][0] for i in path]
                y = [city_coords[i][1] for i in path]
                plt.plot(x, y, marker='o', linestyle='-', label=f"车{k+1}-第{r+1}轮", color=colors(k))
        for i, (x, y) in enumerate(city_coords):
            plt.text(x, y+0.1, city_names[i], ha='center')
        plt.title("多车多轮共享单车调度路径图")
        plt.xlabel("X")
        plt.ylabel("Y")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig("调度路径图.png")
        plt.show()
if __name__ == '__main__':
    print("🚀 模型准备完成，运行中...")
    aco = ACO(max_iter=100)
    aco.run()
    print("✅ 调度完成！")
