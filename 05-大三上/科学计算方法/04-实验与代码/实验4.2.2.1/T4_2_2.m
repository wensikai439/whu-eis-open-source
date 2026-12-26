clc
clear
close all;
A=[-0.02 0.1 -0.2 1.66];
N=length(A)-1;
C=0;
X=4;
Y=huona(N,A,C,X);
disp('测试函数P(x)=-0.02x^3+0.1x^2-0.2x+1.66')
disp('P(4),dP(4),I(4)的值')
fprintf('P(X)=%.4f\ndP(X)=%.4f\nI(X)=%.4f\n',Y(1),Y(2),Y(3))

function Y=huona(N,A,C,X)
% P(X)
b(N+1)=A(1);
for k=N:-1:1
b(k)=A(N+2-k)+b(k+1)*X;
end
Y(1)=b(1);
% P'(X)
d(N)=N*A(1);
for k=N-1:-1:1
d(k)=k*A(N+1-k)+d(k+1)*X;
end
Y(2)=d(1);
% I(X)
i(N+1)=A(1)/(N+1);
for k=N:-1:1
i(k)=A(N+2-k)/k+i(k+1)*X;
end
Y(3)=C+i(1)*X;
end