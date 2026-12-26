clc
clear
close all;
X=1:24;
N=length(X);
u=fminsearch(@E,[0.1 2 4 -0.3 61]);
T1=[58 58 58 58 57 57 57 58 60 64 67 68 66 66 65 64 63 63 62 61 60 60 59 58];
T2=u(1)*cos(u(2).*X)+u(3)*sin(u(4).*X)+u(5);
fprintf('最小二乘曲线为：\nf(x)=%.4fcos(%.4fx)+%.4fsin(%.4fx)+%.4f\n\n',u(1),u(2),u(3),u(4),u(5))
z=sum(power(T2-T1,2));
E2=sqrt(z)/N;
fprintf('最小二乘曲线的均方根误差为：\nE2=%.4f\n\n',E2)
T1=[58 58 58 58 57 57 57 58 60 64 67 68 66 66 65 64 63 63 62 61 60 60 59 58];
x3=1:0.5:24;
T3=u(1)*cos(u(2).*x3)+u(3)*sin(u(4).*x3)+u(5);
figure(1)
plot(x3,T3,'b-','LineWidth',1)
hold on;
grid on;
scatter(X,T1,'red','filled')
ylim([56 72])
legend('f(x)=0.1449cos(2.5885x)+4.4595sin(-0.3342x)+61.8604','原数据点','position',[0.52 0.8 0.1 0.1])
title('二十四小时温度数据点与数据集所求最小二乘曲线','FontSize',15,'FontWeight','bold')
print('1','-dpng')
function z=E(u)
A=u(1);
B=u(2);
C=u(3);
D=u(4);
E=u(5);
X=1:24;
T1=[58 58 58 58 57 57 57 58 60 64 67 68 66 66 65 64 63 63 62 61 60 60 59 58];
T2=A*cos(B.*X)+C*sin(D.*X)+E;
z=sum(power(T2-T1,2));
end

