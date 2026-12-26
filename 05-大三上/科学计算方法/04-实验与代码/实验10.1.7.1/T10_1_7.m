clc
clear
close all;
format short
f=@(x) sin(pi*x);
g=@(x) 0;
a=1;
b=1;
c=1;
h=0.1;
k=0.1;
n=11;
m=11;
r=c*k/h;
r2=r^2;
r22=r^2/2;
s1=1-r^2;
s2=2-2*r^2;
U=zeros(n,m);
for i=2:n-1
U(i,1)=f(h*(i-1));
U(i,2)=s1*f(h*(i-1))+k*g(h*(i-1))+r22*(f(h*i)+f(h*(i-2)));
end
for j=3:m
for i=2:n-1    
U(i,j)=s2*U(i,j-1)+r2*(U(i-1,j-1)+U(i+1,j-1))-U(i,j-2);
end
end
U=U';
[X,Y]=meshgrid(0:0.1:1,0:0.1:1);
figure(1);
surf(X,Y,U)
colorbar
xlabel('X','FontSize',15,'FontWeight','bold')
ylabel('Y','FontSize',15,'FontWeight','bold')
zlabel('U','FontSize',15,'FontWeight','bold','Rotation',0)
title('surf命令得到的近似解图像','FontSize',15,'FontWeight','bold')
print('1','-dpng')
figure(2);
contour(X,Y,U,'ShowText','on','LineWidth',3)
colorbar
xlabel('X','FontSize',15,'FontWeight','bold')
ylabel('Y','FontSize',15,'FontWeight','bold','Rotation',0)
text(1.2,0.5,0,'U','FontSize',15,'FontWeight','bold')
title('contour命令得到的近似解图像','FontSize',15,'FontWeight','bold')
print('2','-dpng')
