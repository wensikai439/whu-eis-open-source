clc
clear
close all;
format long
N=3;
A=[4 1 -1;1 -5 -1;2 -1 -6];
B=[13 -8 -2];
X1=zeros(N,1);
P=zeros(N,1);
delta=1e-9;
% 雅可比迭代
for k=1:20
Y1=A(1,2:N).*P(2:N);
Y2=A(2,[1,3]).*P([1,3]);
Y3=A(3,1:N-1).*P(1:N-1);
X1(1)=(B(1)-sum(Y1(:)))/A(1,1);
X1(2)=(B(2)-sum(Y2(:)))/A(2,2);
X1(3)=(B(3)-sum(Y3(:)))/A(3,3);
err=abs(norm(X1'-P));
relerr=err/(norm(X1)+eps);
P=X1';
if err<delta||relerr<delta
fprintf('雅可比迭代%d次后得到解：',k)
X1
break
end
end
% 高斯赛德尔迭代
X2=zeros(N,1);
P=zeros(N,1);
delta=1e-9;
for k=1:20
for j=1:N
if j==1
G1=A(1,2:N).*P(2:N);
X2(1)=(B(1)-sum(G1(:)))/A(1,1);
elseif j==N
GN=A(N,1:N-1).*(X2(1:N-1)');
X2(N)=(B(N)-sum(GN(:)))/A(N,N);
else
GJ=A(j,1:j-1).*(X2(1:j-1)')+A(j,j+1:N).*P(j+1:N);
X2(j)=(B(j)-sum(GJ(:)))/A(j,j);
end
end
err=abs(norm(X2'-P));
relerr=err/(norm(X2)+eps);
P=X2';
if err<delta||relerr<delta
fprintf('高斯赛德尔迭代%d次后得到解：',k)
X2
break
end
end
