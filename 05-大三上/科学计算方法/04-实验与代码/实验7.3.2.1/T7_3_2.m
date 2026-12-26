clc
clear
close all;
f=@(x) sin(4*x)*exp((-2)*x);
a=0;
b=3;
n=10;
tol=1e-11;
M=1;
h=b-a;
err=1;
J=0;
R=zeros(4,4);
R(1,1)=h*(f(a)+f(b))/2;
while err>tol
J=J+1;
h=h/2;
s=0;
for p=1:M
x=a+h*(2*p-1);
s=s+f(x);
end
R(J+1,1)=R(J,1)/2+h*s;
M=2*M;
for K=1:J
R(J+1,K+1)=R(J+1,K)+(R(J+1,K)-R(J,K))/(4^K-1);
end
err=abs(R(J,J)-R(J+1,K+1));
end
fprintf('龙贝格积分改进%d次后精确到小数点后11位\n积分值为：\n%.11f\n',J+1,R(J+1,K+1))
