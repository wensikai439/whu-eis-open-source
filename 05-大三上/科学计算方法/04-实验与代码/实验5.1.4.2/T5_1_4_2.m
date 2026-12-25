clc
clear
close all;
t=[0.200 0.400 0.600 0.800 1.000];
d=[0.1960 0.7835 1.7630 3.1345 4.8975];
sumdt2=sum(d.*t.^2);
sumt4=sum(t.^4);
A=sumdt2/sumt4;
fprintf('幂曲线拟合为d=%.4ft^2\n',A)
fprintf('重力常量为g=%.4f m*s^(-2)\n',2*A)
