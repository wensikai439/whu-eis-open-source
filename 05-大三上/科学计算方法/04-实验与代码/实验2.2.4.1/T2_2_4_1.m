clc
clear
close all;
f=@(I)500000-300*((1+I/12)^240-1)/(I/12);
a=0.15;
b=0.16;
fa=f(0.15);
fb=f(0.16);
delta=0.0000000001;
for k=1:30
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
c=(a+b)/2;
fc=f(c);
fprintf('用二分法迭代%d次\n当利率为%.10f时\n年金为%.10f美元\n',k,c,500000-fc)
