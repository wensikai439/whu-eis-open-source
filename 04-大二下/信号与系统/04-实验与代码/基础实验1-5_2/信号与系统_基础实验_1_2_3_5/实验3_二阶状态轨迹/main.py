from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy.integrate import solve_ivp

FONT_PATH = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if Path(FONT_PATH).exists():
    font_manager.fontManager.addfont(FONT_PATH)
    plt.rcParams['font.family'] = font_manager.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams['axes.unicode_minus'] = False

OUT = Path(__file__).resolve().parent / 'results'
OUT.mkdir(exist_ok=True)

# 取一组便于观察四种阻尼状态的参数。
# omega0 = 1/sqrt(LC) = 1 rad/s；alpha = R/(2L)
L = 1.0
C = 1.0
omega0 = 1 / np.sqrt(L*C)
T_END = 15.0
t = np.linspace(0, T_END, 3000)

CASES = {
    '过阻尼 R=3': 3.0,      # alpha=1.5 > omega0=1
    '临界阻尼 R=2': 2.0,    # alpha=1.0 = omega0=1
    '欠阻尼 R=1': 1.0,      # alpha=0.5 < omega0=1
    '无阻尼 R=0': 0.0,
}


def analytical_solution(t, R):
    """单位阶跃输入、零初始状态下的 i_L(t)、v_C(t) 解析解。"""
    alpha = R/(2*L)
    w0 = omega0

    if np.isclose(R, 0.0):
        i = np.sin(w0*t)/(L*w0)
        v = 1 - np.cos(w0*t)
        return i, v

    if alpha > w0:  # 过阻尼
        beta = np.sqrt(alpha**2 - w0**2)
        i = np.exp(-alpha*t) * np.sinh(beta*t) / (L*beta)
        v = 1 - np.exp(-alpha*t) * (
            np.cosh(beta*t) + (alpha/beta)*np.sinh(beta*t)
        )
        return i, v

    if np.isclose(alpha, w0):  # 临界阻尼
        i = (t/L) * np.exp(-alpha*t)
        v = 1 - (1 + alpha*t)*np.exp(-alpha*t)
        return i, v

    # 欠阻尼
    w1 = np.sqrt(w0**2 - alpha**2)
    i = np.exp(-alpha*t) * np.sin(w1*t)/(L*w1)
    v = 1 - np.exp(-alpha*t) * (
        np.cos(w1*t) + (alpha/w1)*np.sin(w1*t)
    )
    return i, v


def state_equation(t, x, R):
    """教程中的状态方程：x=[i_L, v_C]，单位阶跃 u(t)=1。"""
    i_l, v_c = x
    u = 1.0
    di = -(R/L)*i_l - (1/L)*v_c + (1/L)*u
    dv = (1/C)*i_l
    return [di, dv]


def numerical_solution(t, R):
    sol = solve_ivp(
        lambda tt, xx: state_equation(tt, xx, R),
        (t[0], t[-1]),
        [0.0, 0.0],
        t_eval=t,
        rtol=1e-9,
        atol=1e-11,
    )
    return sol.y[0], sol.y[1]


# 1) 四种阻尼下单位阶跃响应
fig, axes = plt.subplots(2, 1, figsize=(11, 8), sharex=True)
for name, R in CASES.items():
    i, v = analytical_solution(t, R)
    axes[0].plot(t, v, label=name)
    axes[1].plot(t, i, label=name)
axes[0].axhline(1.0, linestyle='--', linewidth=0.8)
axes[0].set_ylabel('v_C(t) / V')
axes[0].set_title('RLC二阶系统单位阶跃响应：电容电压')
axes[0].grid(True, alpha=0.3)
axes[0].legend()
axes[1].set_xlabel('时间 / s')
axes[1].set_ylabel('i_L(t) / A')
axes[1].set_title('RLC二阶系统单位阶跃响应：电感电流')
axes[1].grid(True, alpha=0.3)
axes[1].legend()
fig.tight_layout()
fig.savefig(OUT / '01_四种阻尼_单位阶跃响应.png', dpi=180)
plt.show()
plt.close(fig)

# 2) 状态轨迹：横轴 i_L，纵轴 v_C，相当于示波器XY显示
fig, axes = plt.subplots(2, 2, figsize=(10, 9))
for ax, (name, R) in zip(axes.ravel(), CASES.items()):
    i, v = analytical_solution(t, R)
    ax.plot(i, v, linewidth=1.3)
    ax.scatter([i[0]], [v[0]], s=30, label='起点 (0,0)')
    ax.scatter([0], [1], s=30, marker='x', label='平衡点 (0,1)')
    ax.set_xlabel('i_L(t) / A')
    ax.set_ylabel('v_C(t) / V')
    ax.set_title(name)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)
fig.suptitle('二阶系统状态轨迹（i_L - v_C 平面）')
fig.tight_layout()
fig.savefig(OUT / '02_四种阻尼_状态轨迹.png', dpi=180)
plt.show()
plt.close(fig)

# 3) 用数值方法解微分方程，并和解析解比较（四种情况都验证误差）
errors = []
fig, axes = plt.subplots(2, 2, figsize=(11, 9))
for ax, (name, R) in zip(axes.ravel(), CASES.items()):
    ia, va = analytical_solution(t, R)
    inum, vnum = numerical_solution(t, R)
    err = max(np.max(np.abs(ia-inum)), np.max(np.abs(va-vnum)))
    errors.append((name, err))
    ax.plot(t, va, linewidth=1.3, label='解析解 v_C')
    ax.plot(t, vnum, linestyle='--', linewidth=1.0, label='数值解 v_C')
    ax.set_title(f'{name}，最大误差={err:.2e}')
    ax.set_xlabel('时间 / s')
    ax.set_ylabel('v_C(t) / V')
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)
fig.suptitle('状态方程数值解与解析解对比')
fig.tight_layout()
fig.savefig(OUT / '03_解析解与数值解对比.png', dpi=180)
plt.show()
plt.close(fig)

# 4) 参数表和观察结论
with open(OUT / '参数与结论.txt', 'w', encoding='utf-8') as f:
    f.write(f'L={L} H, C={C} F, omega0={omega0:.6f} rad/s\n\n')
    for name, R in CASES.items():
        alpha = R/(2*L)
        f.write(f'{name}: R={R}, alpha={alpha:.6f}, alpha/omega0={alpha/omega0:.3f}\n')
    f.write('\n数值解与解析解最大误差：\n')
    for name, err in errors:
        f.write(f'{name}: {err:.3e}\n')
    f.write('\n观察结论：\n')
    f.write('1. 过阻尼：状态不振荡，较缓慢地趋向平衡点 (i_L,v_C)=(0,1)。\n')
    f.write('2. 临界阻尼：不振荡且在无超调条件下较快趋向平衡点。\n')
    f.write('3. 欠阻尼：时域响应衰减振荡，状态轨迹围绕平衡点螺旋收敛。\n')
    f.write('4. R=0无阻尼：能量在L、C间交换，状态轨迹形成闭合曲线，不收敛。\n')

print('实验3完成，结果保存在 results/。')
