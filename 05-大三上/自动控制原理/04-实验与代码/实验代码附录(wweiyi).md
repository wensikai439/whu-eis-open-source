# 附录：代码

## 实验一

为使用库得到，无代码

## 实验二

```matlab
b = [1 3 7];
a = [1 4 6 4 1];
sys = tf(b,a);
[y,tout] = step(sys);

figure(1)


figure('Position', [100, 100, 1200, 800], 'Color', 'white');

plot(tout, y,'LineWidth',3,'Color',"k");
title('阶跃响应曲线', 'FontSize', 12, 'Color', 'black');
xlabel('时间 (s)', 'Color', 'black');
ylabel('幅度', 'Color', 'black');
set(gca, 'Color', 'white', 'XColor', 'black', 'YColor', 'black', 'GridColor', [0.3 0.3 0.3]);
grid on;

wn = 2;
zeta = [0 0.25 0.5 1 2];
figure('Color', 'white');
for i = 1:5
    b = [wn^2];
    a = [1 2*zeta(i)*wn wn*wn];
    sys = tf(b,a);
    [y,tout] = step(sys,10);

    
    subplot(3,2,i)
    plot(tout, y,'LineWidth',2.5,'Color',"k");
    title("典型二阶系统在w_n = 2,ζ = "+num2str(zeta(i))+"的阶跃响应",'FontSize', 12, 'Color', 'black');
    xlim([0,10])
    xlabel('频率 (Hz)', 'Color', 'black');
    ylabel('幅度', 'Color', 'black');
    set(gca, 'Color', 'white', 'XColor', 'black', 'YColor', 'black', 'GridColor', [0.3 0.3 0.3]);
    grid on;
end


zeta = 0.25;

fprintf('\nζ = %.2f, ωn = %.2f 时的性能指标计算：\n', zeta, wn);

% 计算超调量 σ_p
sigma_p = exp(-pi*zeta/sqrt(1-zeta^2)) * 100;
fprintf('超调量 σ_p = %.2f%%\n', sigma_p);

% 计算上升时间 t_r (10%~90%)
beta = acos(zeta);
omega_d = wn * sqrt(1-zeta^2);
t_r = (pi - beta) / omega_d;
fprintf('上升时间 t_r = %.4f s\n', t_r);

% 计算调节时间 t_s (2%误差带)
t_s_2 = 4 / (zeta * wn);
fprintf('调节时间 t_s(2%%) = %.4f s\n', t_s_2);

% 计算稳态误差 e_ss
num = wn^2;
den = [1, 2*zeta*wn, wn^2];
sys = tf(num, den);
[y, t] = step(sys, 0:0.01:20);
e_ss = 1 - y(end);
fprintf('稳态误差 e_ss = %.6f\n', e_ss);

wn = [1 2 4 6];
zeta = 0.25;
figure('Color', 'white');
for i = 1:4
    b = wn(i)^2;
    a = [1 2*zeta*wn(i) wn(i)^2];
    sys = tf(b,a);
    [y,tout] = step(sys,60/wn(i)/2);

    
    subplot(2,2,i)
    plot(tout, y,'LineWidth',2.5,'Color',"k");
    title("典型二阶系统在w_n = "+num2str(wn(i))+",ζ = 0.25的阶跃响应",'FontSize', 12, 'Color', 'black');
    xlim([0,60/wn(i)/2])
    xlabel('频率 (Hz)', 'Color', 'black');
    ylabel('幅度', 'Color', 'black');
    set(gca, 'Color', 'white', 'XColor', 'black', 'YColor', 'black', 'GridColor', [0.3 0.3 0.3]);
    grid on;
end

r = roots([2,1,3,5,10]);
disp("特征方程的根如下")
disp(r)
```



## 实验三

```matlab
clear all
close all

G = tf(1, [conv([1 2 2],[1 6 13]), 0]);

[num, den] = tfdata(G, 'v');
tf_str = 'G(s) = ';
num_str = poly2str(num, 's');
den_str = poly2str(den, 's');
tf_str = [tf_str, num_str, ' / ', den_str];

zeta = 0.1:0.1:1;
wn = 1:10;

figure
hold on
sgrid(zeta, wn)
rlocus(G)
title(['根轨迹图: ', tf_str], 'FontSize', 10)

[k, r] = rlocfind(G);

fprintf('选择的增益 k = %.4f\n', k);
fprintf('对应的极点位置:\n');
disp(r);

fprintf("因此使系统稳定的k的取值范围为("+num2str(k)+",+∞)");



G = tf([1 12],[conv(conv([1 1],[1 12 100]),[1 10])]);


[num, den] = tfdata(G, 'v');
tf_str = 'G(s) = ';
num_str = poly2str(num, 's');
den_str = poly2str(den, 's');
tf_str = [tf_str, num_str, ' / ', den_str];


zeta = 0.1:0.1:1;
wn = 1:10:100;


figure
hold on
sgrid(zeta, wn)
rlocus(G)
title(['根轨迹图: ', tf_str], 'FontSize', 10)


[k, r] = rlocfind(G);


fprintf('选择的增益 k = %.4f\n', k);
fprintf('对应的极点位置:\n');
disp(r);

fprintf("因此使系统稳定的k的取值范围为("+num2str(k)+",+∞)");

clear all
close all
% 创建传递函数
G = tf([0.05 1],[conv([0.0714 1],[0.012 0.1 1]),0]);

% 获取传递函数信息
[num, den] = tfdata(G, 'v');
tf_str = 'G(s) = ';
num_str = poly2str(num, 's');
den_str = poly2str(den, 's');
tf_str = [tf_str, num_str, ' / ', den_str];

% 设置阻尼比和自然频率范围
zeta = 0.1:0.1:1;
wn = 1:10:100;

% 先绘制根轨迹
figure
hold on
sgrid(zeta, wn)
rlocus(G)
title(['根轨迹图: ', tf_str], 'FontSize', 10)

% 选择点并获取增益和极点位置
[k, r] = rlocfind(G);

% 显示选择的增益和极点
fprintf('选择的增益 k = %.4f\n', k);
fprintf('对应的极点位置:\n');
disp(r);

fprintf("因此使系统稳定的k的取值范围为("+num2str(k)+",+∞)");

```

## 实验四

```matlab

wn = 2;
zeta = [0.1 0.3 0.5 0.8 2];
figure
for i = 1:5
    b = [wn^2];
    a = [1 2*zeta(i)*wn wn*wn];


   
    subplot(3,2,i)
    nyquist(b,a)
    title("典型二阶系统在w_n = 2,ζ = "+num2str(zeta(i))+"的阶跃响应",'FontSize', 12, 'Color', 'white');
    grid on;
end



clear all; close all; clc;

b1 = 10;
a1 = [conv([5,-1],[1,5]),0,0];

b2 = 8*[1 1];
a2 = [conv([1,15],[1,6,10]),0,0];

b3 = 4*[1/3 1];
a3 = [conv(conv([0.02,1],[0.05,1]),[0.1 1]),0];

a = {a1,a2,a3};
b = {b1,b2,b3};
system_names = {'系统1', '系统2', '系统3'};

for i = 1:3
    figure('Position', [100, 100, 1000, 700]);
    

    sys = tf(b{i}, a{i});
    
    % 1. Nyquist曲线
    subplot(2,2,1)
    nyquist(sys);
    title([system_names{i}, ' - Nyquist曲线'], 'FontSize', 11);
    grid on;
    hold on;
    plot(-1, 0, 'ro', 'MarkerSize', 8, 'LineWidth', 2); % 标记(-1,j0)点
    hold off;
    
    % 2. Bode图
    subplot(2,2,2)
    bode(sys);
    title([system_names{i}, ' - Bode图'], 'FontSize', 11);
    grid on;
    
    % 3. Nichols图
    subplot(2,2,3)
    nichols(sys);
    title([system_names{i}, ' - Nichols图'], 'FontSize', 11);
    grid on;
    
    % 4. 阶跃响应
    subplot(2,2,4)
    % 创建单位负反馈闭环系统
    sys_closed = feedback(sys, 1);
    [y, tout] = step(sys_closed, 0:0.01:10); % 添加时间向量，避免超调
    plot(tout, y, 'b-', 'LineWidth', 1.5);
    
    % 添加基本标签和网格
    xlabel('时间 (s)', 'FontSize', 10);
    ylabel('输出', 'FontSize', 10);
    title([system_names{i}, ' - 闭环阶跃响应'], 'FontSize', 11);
    grid on;
    
    % 添加稳态线
    if ~isempty(y)
        hold on;
        y_steady = y(end);
        plot([tout(1), tout(end)], [y_steady, y_steady], 'r--', 'LineWidth', 1);
        text(tout(end), y_steady, sprintf('稳态值: %.4f', y_steady), ...
            'FontSize', 9, 'VerticalAlignment', 'bottom');
        hold off;
        

        y_max = max(y);
        y_min = min(y);
        y_range = y_max - y_min;
        ylim([min(0, y_min - 0.1*y_range), max(1, y_max + 0.1*y_range)]);
    end
    

    sgtitle([system_names{i}], 'FontSize', 12, 'FontWeight', 'bold');
end

fprintf('分析完成！\n');


num = [1 1];
den = [0.1 1 0 0];
[gm,pm,wcg,wcp] = margin(num,den);
gm
pm
wcg
wcp


```

