clc
clear
close all;
format short
X=[0 0.2 0.4 0.6 0.8 1.0];
W=length(X);
N=W-1;
L=zeros(W,W);
f=@(x) exp(x);
Y=f(X);
for k=1:N+1
V=1;
for j=1:N+1
if k~=j
V=conv(V,poly(X(j)))/(X(k)-X(j));
end
end
L(k,:)=V;
end
disp('拉格朗日逼近的五次插值多项式曲线的系数是：')
A=Y*L
F=@(x) A(1)*x.^5+A(2)*x.^4+A(3)*x.^3+A(4)*x.^2+A(5).*x+A(6);
x=0:0.01:1;
figure(1)
plot(x,f(x),'b-','lineWidth',2)
hold on;
plot(x,F(x),'r.-','lineWidth',1)
scatter(X,Y,'green','filled')
grid on;
for i=1:6
if i==1
text(X(i)+0.03,Y(i)+0.12,num2str(Y(i)))
elseif i>1&&i<6
text(X(i)-0.1,Y(i)+0.1,num2str(Y(i)))
else
text(X(i)-0.15,Y(i)-0.05,num2str(Y(i)))
end
end
legend('原曲线f(x)=e^x','拉格朗日逼近曲线P(x)','position',[0.3 0.8 0.1 0.1])
title('f(x)=e^x与其拉格朗日逼近的五次插值多项式曲线图','FontSize',15,'FontWeight','bold')
print('1','-dpng')
