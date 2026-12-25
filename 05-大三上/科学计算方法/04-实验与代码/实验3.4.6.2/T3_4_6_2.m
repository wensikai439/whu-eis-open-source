clc
clear
close all;
N=7;
A=[1 0 0 0 0 0 0;...
   1 1 1 1 1 1 1;...
   1 2 4 8 16 32 64;...
   1 3 9 27 81 243 729;...
   1 4 16 64 256 1024 4096;...
   1 5 25 125 625 3125 15625;...
   1 6 36 216 1296 7776 46656];
B=[1 3 2 1 3 2 1]';
X=zeros(N,1);
c=zeros(1,N+1);
Aug=[A B];
for p=1:N-1
[a,j]=max(abs(Aug(p:N,p)));
C=Aug(p,:);
Aug(p,:)=Aug(j+p-1,:);
Aug(j+p-1,:)=C;
if Aug(p,p)==0
disp('A不是非奇异矩阵，AX=B无唯一解')
break
end
for k=p+1:N
m=Aug(k,p)/Aug(p,p);
Aug(k,p:N+1)=Aug(k,p:N+1)-m*Aug(p,p:N+1);
end
end
X=backsub(Aug(1:N,1:N),Aug(1:N,N+1))

figure;
x=0:0.01:6;
y=X(1)+X(2)*x+X(3)*x.^2+X(4)*x.^3+X(5)*x.^4+X(6)*x.^5+X(7)*x.^6;
plot(x,y,'b-','LineWidth',1)
hold on;
grid on;
scatter([0 1 2 3 4 5 6],[1 3 2 1 3 2 1],'red','filled','LineWidth',1)
legend('六次多项式曲线','多项式经过的点','Location','southwest')
xlabel('X','FontSize',12,'FontWeight','bold')
ylabel('Y','Rotation',0,'FontSize',12,'FontWeight','bold')
title('Y=1-1.8X+11.025X^2-10.5625X^3+3.9375X^4-0.6375X^5+0.0375X^6的函数图像','FontSize',12,'FontWeight','bold')
print('1','-dpng')
x2=0:6;
y2=X(1)+X(2)*x2+X(3)*x2.^2+X(4)*x2.^3+X(5)*x2.^4+X(6)*x2.^5+X(7)*x2.^6;
name={'n','y','f(n)'};
m=[name;num2cell([x2' [1 3 2 1 3 2 1]' y2'])];
E=sqrt(sum(power((y2-[1 3 2 1 3 2 1]),2))/length(x2))
function X=backsub(A,B)
n=length(B);
X=zeros(n,1);
X(n)=B(n)/A(n,n);
for k=n-1:-1:1
X(k)=(B(k)-A(k,k+1:n)*X(k+1:n))/A(k,k);
end
end

