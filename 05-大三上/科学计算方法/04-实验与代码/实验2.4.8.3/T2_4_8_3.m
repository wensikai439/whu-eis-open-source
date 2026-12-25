clc
clear
close all;
delta=1e-10;
% sqrt(8)的近似值
f=@(x) (x+8/x)/2;
p0=3;
for k=1:10
p1=f(p0);
err=abs(p1-p0);
relerr=2*err/(abs(p1)+delta);
p0=p1;
y=f(p0);
if(err<delta)|(relerr<delta)
fprintf('sqrt(8)的近似值为%.10f\n',y)
break
end
end

% sqrt(91)的近似值
f=@(x) (x+91/x)/2;
p0=10;
for k=1:10
p1=f(p0);
err=abs(p1-p0);
relerr=2*err/(abs(p1)+delta);
p0=p1;
y=f(p0);
if(err<delta)|(relerr<delta)
fprintf('sqrt(91)的近似值为%.10f\n',y)
break
end
end

% -sqrt(8)的近似值
f=@(x) (x+8/x)/2;
p0=-3;
for k=1:10
p1=f(p0);
err=abs(p1-p0);
relerr=2*err/(abs(p1)+delta);
p0=p1;
y=f(p0);
if(err<delta)|(relerr<delta)
fprintf('-sqrt(8)的近似值为%.10f\n',y)
break
end
end