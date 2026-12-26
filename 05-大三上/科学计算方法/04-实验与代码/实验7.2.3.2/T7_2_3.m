clc
clear
close all;
format long
f=@(x) x.^3;
F=@(x) sqrt(9*x^4+1);
% 组合梯形积分
a=0;
b=1;
M=10;
h=(b-a)/M;
s=0;
for k=1:M-1
x=a+h*k;
s=s+F(x);
end
s=h*(F(a)+F(b))/2+h*s;
fprintf('组合梯形积分求得弧长为：\n%.11f\n\n',s)
% 组合辛普森积分
a=0;
b=1;
M=5;
h=(b-a)/(2*M);
s1=0;
s2=0;
for k=1:M
x=a+h*(2*k-1);
s1=s1+F(x);
end
for k=1:M-1
x=a+h*2*k;
s2=s2+F(x);
end
S=h*(F(a)+F(b)+4*s1+2*s2)/3;
fprintf('组合辛普森积分求得弧长为：\n%.11f\n\n',S)