clc
clear
close all;
y=@(t) (1/10+t).*exp((-2).*t);
f=@(t,y) exp((-2)*t)-2*y;
df=@(t,y) [exp((-2)*t)-2*y -2*exp((-2)*t)-2*(exp((-2)*t)-2*y) 4*exp((-2)*t)-2*(-2*exp((-2)*t)-2*(exp((-2)*t)-2*y)) -8*exp((-2)*t)-2*(4*exp((-2)*t)-2*(-2*exp((-2)*t)-2*(exp((-2)*t)-2*y)))];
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
D1=df(T1(j),Y1(j));
Y1(j+1)=Y1(j)+h1*(D1(1)+h1*(D1(2)/2+h1*(D1(3)/6+h1*D1(4)/24)));
end
E1=abs(y(2)-Y1(M1+1));
fprintf('t=2时h=0.1的四次泰勒方法近似值为：%.12f\n',Y1(M1+1))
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
D2=df(T2(j),Y2(j));
Y2(j+1)=Y2(j)+h2*(D2(1)+h2*(D2(2)/2+h2*(D2(3)/6+h2*D2(4)/24)));
end
E2=abs(y(2)-Y2(M2+1));
fprintf('t=2时h=0.05的四次泰勒方法近似值为：%.12f\n',Y2(M2+1))
fprintf('最终全局误差为：E2=%.12f\n\n',E2)
disp('由于E2约等于E1/16，符合预期')
figure(1);
t=0:0.01:2;
plot(t,y(t),'LineWidth',1)
hold on;
plot(T1,Y1,'LineWidth',1)
plot(T2,Y2,'LineWidth',1)
grid on;
legend('原方程','步长为0.1的近似解','步长为0.05的近似解')
title('方程y(t)=(1/10+t)e^-^2^t及其四次泰勒方法近似解曲线图像','FontSize',15,'FontWeight','bold')
print('1','-dpng')