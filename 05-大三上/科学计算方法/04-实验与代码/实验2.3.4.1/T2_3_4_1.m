clc
clear
close all;
f=@(x) 1000000*x^3-111000*x^2+1110*x-1;
% 求解根近似值
for k=-2:0.0001:2
if f(k)*f(k-0.0001)<0
break
end
if f(k)<0.0001&&(f(k)-f(k-0.0001))*(f(k+0.0001)-f(k))<0
break
end
end
x=k;
fprintf('求解根近似值位置为x=%.4f\n',x)
% 二分法
a=-2;
b=2;
fa=f(-2);
fb=f(2);
delta=0.000000000001;
for k=1:50
if fa*fb>0
disp('[-2,2]区间内没有方程的根')
break
end
c=(a+b)/2;
fc=f(c);
if fc==0
a=c;
b=c;
elseif fb*fc>0
b=c;
fb=fc;
elseif fb*fc<0
a=c;
fa=fc;
end
if abs(b-a)<delta
break
end
end
k;
x=(a+b)/2;
fprintf('用二分法迭代%d次，根的近似值为x=%.12f\n',k,x)
% 试值法
a=-2;
b=2;
fa=f(-2);
fb=f(2);
delta=0.000000000001;
for k=1:20000
if fa*fb>0
disp('[-2,2]区间内没有方程的根')
break
end
dx=fb* (b-a)/(fb-fa) ;
c=b-dx;
ac=c-a;
fc=f(c);
if fc==0
a=c;
b=c;
break
elseif fb*fc>0
b=c;
fb=fc;
elseif fb*fc<0
a=c;
fa=fc;
end
dx=min(abs(dx),ac);
if c<(0.1+delta)&&c>(0.1-delta)
break
end
end
fprintf('用试值法迭代%d次，根的近似值为x=%.12f\n',k,c)
