clc
clear
close all;
y=@(t) (1/10+t).*exp((-2).*t);
f=@(t,y) exp((-2)*t)-2*y;
fprintf('t=2时y(2)的值为：%.12f\n\n',y(2))
% h=0.1，执行20步
a=0;
b=2;
M1=20;
h1=0.1;
T1=a:h1:b;
Y1=zeros(1,M1+1);
Y1(1)=1/10;
for j=1:M1
Y1(j+1)=Y1(j)+h1*f(T1(j),Y1(j));
end
E1=abs(y(2)-Y1(M1+1));
fprintf('t=2时h=0.1的欧拉方法近似值为：%.12f\n',Y1(M1+1))
fprintf('最终全局误差为：E1=%.12f\n\n',E1)
% h=0.05，执行40步
a=0;
b=2;
M2=40;
h2=0.05;
T2=a:h2:b;
Y2=zeros(1,M2+1);
Y2(1)=1/10;
for j=1:M2
Y2(j+1)=Y2(j)+h2*f(T2(j),Y2(j));
end
E2=abs(y(2)-Y2(M2+1));
fprintf('t=2时h=0.05的欧拉方法近似值为：%.12f\n',Y2(M2+1))
fprintf('最终全局误差为：E2=%.12f\n\n',E2)
disp('由于E2约等于E1/2，符合预期')
figure(1);
t=0:0.01:2;
plot(t,y(t),'LineWidth',1)
hold on;
plot(T1,Y1,'LineWidth',1)
plot(T2,Y2,'LineWidth',1)
grid on;
legend('原方程','步长为0.1的近似解','步长为0.05的近似解')
title('方程y(t)=(1/10+t)e^-^2^t及其欧拉方法近似解曲线图像','FontSize',15,'FontWeight','bold')
print('1','-dpng')