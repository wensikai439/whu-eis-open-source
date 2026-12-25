clc
clear
close all;
format short
f=@(x) x+2./x;
X1=[1 2 2.5];
X2=[0.5 1 2 2.5];
Y1=f(X1);
Y2=f(X2);
fprintf('原函数f(1.5)=%.4f\n',f(1.5))
fprintf('原函数f(1.2)=%.4f\n\n',f(1.2))

N1=length(X1);
D1=zeros(N1,N1);
D1(:,1)=Y1';
for j=2:N1
for k=j:N1
D1(k,j)=(D1(k,j-1)-D1(k-1,j-1))/(X1(k)-X1(k+1-j));
end
end
C1=D1(N1,N1);
for k=(N1-1):-1:1
C1=conv(C1,poly(X1(k)));
m1=length(C1);
C1(m1)=C1(m1)+D1(k,k);
end
F1=@(x) C1(1)*x.^2+C1(2).*x+C1(3);
fprintf('二次牛顿插值多项式F(x)=%.4fx^2%.4fx+%.4f\n',C1(1),C1(2),C1(3))
fprintf('二次牛顿插值多项式F(1.5)=%.4f\n',F1(1.5))
fprintf('二次牛顿插值多项式F(1.2)=%.4f\n\n',F1(1.2))

N2=length(X2);
D2=zeros(N2,N2);
D2(:,1)=Y2';
for j=2:N2
for k=j:N2
D2(k,j)=(D2(k,j-1)-D2(k-1,j-1))/(X2(k)-X2(k+1-j));
end
end
C2=D2(N2,N2);
for k=(N2-1):-1:1
C2=conv(C2,poly(X2(k)));
m2=length(C2);
C2(m2)=C2(m2)+D2(k,k);
end
F2=@(x) C2(1)*x.^3+C2(2)*x.^2+C2(3).*x+C2(4);
fprintf('三次牛顿插值多项式F(x)=%.4fx^3+%.4fx^2%.4fx+%.4f\n',C2(1),C2(2),C2(3),C2(4))
fprintf('三次牛顿插值多项式F(1.5)=%.4f\n',F2(1.5))
fprintf('三次牛顿插值多项式F(1.2)=%.4f\n',F2(1.2))