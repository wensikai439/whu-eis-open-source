import torch
import torch.nn as nn
import numpy as np
import matplotlib.pyplot as plt
from torch.optim import Optimizer
import math

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 设置中文字体为黑体
plt.rcParams['axes.unicode_minus'] = False    # 解决负号 '-' 显示为方块的问题

class DFP(Optimizer):
    """
       基于拟牛顿法中给定的DFP公式实现的优化器
    """
    def __init__(self, params, lr=1e-2):
        if lr < 0.0:
            raise ValueError("Invalid learning rate: {}".format(lr))
        defaults = dict(lr=lr)
        super(DFP, self).__init__(params, defaults)

    @torch.no_grad()
    def step(self, closure=None):
        """使用DFP公式执行单个优化步骤"""
        loss = None
        if closure is not None:
            with torch.enable_grad():
                loss = closure()

        for group in self.param_groups:
            lr = group['lr']

            for p in group['params']:
                if p.grad is None:
                    continue

                grad = p.grad
                state = self.state[p]

                # 初始化Hessian近似为单位矩阵
                if len(state) == 0:
                    state['H'] = torch.eye(p.numel(), device=p.device)
                    state['x_prev'] = p.detach().view(-1).clone()
                    state['g_prev'] = grad.detach().view(-1).clone()
                    continue  # 跳过第一次迭代

                # 展平参数和梯度
                x = p.view(-1)
                g = grad.view(-1)

                # 计算搜索方向
                d = -state['H'].mv(g)

                # 线搜索以确定步长（这里简化了）
                # 实际中，你需要实现一个适当的线搜索方法
                s = lr * d

                # 保存当前参数和梯度，供下一次迭代使用
                x_prev = state['x_prev']
                g_prev = state['g_prev']

                # 更新参数
                x.add_(s)

                # 计算y（梯度差异）
                y = g - g_prev

                # 计算DFP更新的两个项
                s_k = s
                y_k = y
                Hy_k = state['H'].mv(y_k)

                # 计算分母
                sTy = s_k.dot(y_k)
                yTHy = y_k.dot(Hy_k)

                # 避免除以零
                if sTy <= 0 or yTHy <= 0:
                    # 如果分母非正，则重置Hessian近似为单位矩阵
                    state['H'] = torch.eye(p.numel(), device=p.device)
                else:
                    # 计算秩-1更新
                    rank1 = (s_k.unsqueeze(1) @ s_k.unsqueeze(0)) / sTy
                    rank2 = (state['H'] @ y_k.unsqueeze(1) @ y_k.unsqueeze(0) @ state['H']) / yTHy
                    state['H'] = state['H'] + rank1 - rank2

                # 更新上一轮的状态
                state['x_prev'] = x.detach().clone()
                state['g_prev'] = g.detach().clone()


        return loss

# 定义精确解函数
def exact_solution(x):
    return x ** 4 / 5 + 1 / (5 * x)


# 定义神经网络模型
class NeuralNetwork(nn.Module):
    def __init__(self, hidden_neurons):
        super(NeuralNetwork, self).__init__()
        self.layer1 = nn.Linear(1, hidden_neurons)
        self.layer2 = nn.Linear(hidden_neurons, hidden_neurons)
        self.layer3 = nn.Linear(hidden_neurons, 1)
        self.activation = torch.tanh  # 使用tanh激活函数

    def forward(self, x):
        x = self.activation(self.layer1(x))
        x = self.activation(self.layer2(x))
        x = self.layer3(x)
        return x


# 定义损失函数
def compute_loss(model, x_points, exact_sol):
    # 确保 x_points 启用了梯度计算
    x_points.requires_grad = True

    # 前向传播计算预测值
    y_pred = model(x_points)

    # 计算微分项
    dy_dx = torch.autograd.grad(y_pred.sum(), x_points, create_graph=True, retain_graph=True)[0]

    # 计算微分方程残差
    residual = dy_dx + y_pred / x_points - x_points ** 3

    # 计算初始条件残差
    y1_pred = model(torch.tensor([[1.0]], requires_grad=True))
    initial_residual = y1_pred - 2 / 5

    # 总损失为残差的平方和加上初始条件残差的平方
    loss = torch.mean(residual ** 2) + initial_residual ** 2
    return loss


# 训练函数
def train_model(model, optimizer, x_points, exact_sol, max_iter=5000, tol=1e-6):
    losses = []
    for i in range(max_iter):
        # 定义 closure 函数
        def closure():
            optimizer.zero_grad()
            loss = compute_loss(model, x_points, exact_sol)
            loss.backward()
            return loss

        # 使用 closure 函数进行优化
        loss = optimizer.step(closure)
        losses.append(loss.item())

        # 打印训练进度
        if (i + 1) % 1000 == 0:
            print(f"Iteration {i + 1}, Loss: {loss.item():.6f}")

        # 检查收敛条件
        if i > 100 and abs(losses[-1] - losses[-100]) < tol:
            print("Converged!")
            break

    return losses


# 比较 BFGS 和 DFP 算法
def compare_optimizers(hidden_neurons_list, num_points=100):
    # 在区间 [1, 2] 上生成均匀分布的点
    x = np.linspace(1, 2, num_points)
    x_points = torch.tensor(x.reshape(-1, 1), dtype=torch.float32)
    exact_sol = exact_solution(x)

    # 比较不同隐藏神经元数量和优化算法
    results = []
    for hidden_neurons in hidden_neurons_list:
        print(f"\nTraining with {hidden_neurons} hidden neurons:")

        # 初始化神经网络
        model = NeuralNetwork(hidden_neurons)

        # 使用 BFGS 优化器
        print("Using BFGS optimizer:")
        optimizer_bfgs = torch.optim.LBFGS(model.parameters(), lr=0.01, max_iter=20)
        losses_bfgs = train_model(model, optimizer_bfgs, x_points, exact_sol)
        y_pred_bfgs = model(x_points).detach().numpy().flatten()
        error_bfgs = np.mean((y_pred_bfgs - exact_sol) ** 2)
        iter_bfgs = len(losses_bfgs)
        results.append(('BFGS', hidden_neurons, error_bfgs, iter_bfgs))

        # 使用 DFP 优化器
        print("\nUsing DFP optimizer:")
        # 这里需要自定义 DFP 优化器，因为 PyTorch 没有直接实现 DFP
        # DFP 是一种拟牛顿方法，其更新公式为：
        # H_{k+1} = (I - ρ_k s_k y_k^T) H_k (I - ρ_k y_k s_k^T) + ρ_k s_k s_k^T
        # 其中 s_k = x_{k+1} - x_k，y_k = g_{k+1} - g_k，ρ_k = 1/(y_k^T s_k)
        # 实现 DFP 需要维护海森矩阵的近似

        # 由于实现 DFP 比较复杂，这里我们使用一个简化的版本
        # 或者使用其他优化器作为替代
        # 为了演示目的，我们这里使用 SGD 优化器作为替代
        optimizer_dfp = DFP(model.parameters(), lr=0.001)
        losses_dfp = train_model(model, optimizer_dfp, x_points, exact_sol)
        y_pred_dfp = model(x_points).detach().numpy().flatten()
        error_dfp = np.mean((y_pred_dfp - exact_sol) ** 2)
        iter_dfp = len(losses_dfp)
        results.append(('DFP', hidden_neurons, error_dfp, iter_dfp))

    return results, x, exact_sol, y_pred_bfgs, y_pred_dfp


# 主函数
if __name__ == "__main__":
    # 设置隐藏神经元数量列表
    hidden_neurons_list = [3]

    # 比较优化算法
    results, x, exact_sol, y_pred_bfgs, y_pred_dfp = compare_optimizers(hidden_neurons_list)

    # 打印结果
    print("\nComparison Results:")
    print("Optimizer | Hidden Neurons | Error | Iterations")
    print("-----------------------------------------------")
    for result in results:
      print(f"{result[0]:8} | {result[1]:14} | {result[2]:.6f} | {result[3]}")

# 绘制结果
plt.figure(figsize=(10, 6))
plt.plot(x, y_pred_bfgs, color='#FF5733',label='BFGS预测',linewidth=5.0)
print(exact_sol,y_pred_bfgs,y_pred_dfp)
plt.plot(x, y_pred_dfp, color=(0.2, 0.4, 0.3),label='DFP预测',linewidth=3.5)
plt.plot(x, exact_sol, color='yellow',label='精确解', linestyle='--')
plt.xlabel('x')
plt.ylabel('y')
plt.title('BFGS与DFP优化算法求解常微分方程比较')
plt.legend()
plt.show()

# 绘制 BFGS 单独结果
plt.figure(figsize=(10, 6))
plt.plot(x, y_pred_bfgs, color='#FF5733', label='BFGS预测', linewidth=3.5)
plt.plot(x, exact_sol, color='black', label='精确解', linestyle='--')
plt.xlabel('x')
plt.ylabel('y')
plt.title('BFGS预测与精确解对比')
plt.legend()
plt.savefig('bfgs_prediction.png', dpi=300, bbox_inches='tight')
plt.show()

# 绘制 DFP 单独结果
plt.figure(figsize=(10, 6))
plt.plot(x, y_pred_dfp, color=(0.2, 0.4, 0.3), label='DFP预测', linewidth=3.5)
plt.plot(x, exact_sol, color='black', label='精确解', linestyle='--')
plt.xlabel('x')
plt.ylabel('y')
plt.title('DFP预测与精确解对比')
plt.legend()
plt.savefig('dfp_prediction.png', dpi=300, bbox_inches='tight')
plt.show()
