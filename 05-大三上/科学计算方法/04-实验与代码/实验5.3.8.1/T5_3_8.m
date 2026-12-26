clc
clear
close all;
t=[0 2 4 6 8];
d=[0 40 160 300 480];
dS0=0;
dS8=98;
N=length(t)-1;
H=diff(t);
D=diff(d)./H;
A=H(2:N-1);
B=2*(H(1:N-1)+H(2:N));
C=H(2:N);
U=6*diff(D);
B(1)=B(1)-H(1)/2;
U(1)=U(1)-3*(D(1)-dS0);
B(N-1)=B(N-1)-H(N)/2;
U(N-1)=U(N-1)-3*(dS8-D(N));
S=zeros(N,4);
for k=2:N-1
temp=A(k-1)/B(k-1);
B(k)=B(k)-temp*C(k-1);
U(k)=U(k)-temp*U(k-1);
end
M(N)=U(N-1)/B(N-1);
for k=N-2:-1:1
M(k+1)=(U(k)-C(k)*M(k+2))/B(k);
end
M(1)=3*(D(1)-dS0)/H(1)-M(2)/2;
M(N+1)=3*(dS8-D(N))/H(N)-M(N)/2;
for k=0:N-1
S(k+1,1)=(M(k+2)-M(k+1))/(6*H(k+1));
S(k+1,2)=M(k+1)/2;
S(k+1,3)=D(k+1)-H(k+1)*(2*M(k+1)+M(k+2))/6;
S(k+1,4)=d(k+1);
end
disp('样条系数为：')
fprintf('S0(x)=%.4fx^3+%.4fx^2\n',S(1,1),S(1,2))
fprintf('S1(x)=%.4fx^3+%.4fx^2+%.4fx+%.4f\n',S(2,1),S(2,2),S(2,3),S(2,4))
fprintf('S2(x)=%.4fx^3%.4fx^2+%.4fx+%.4f\n',S(3,1),S(3,2),S(3,3),S(3,4))
fprintf('S3(x)=%.4fx^3+%.4fx^2+%.4fx+%.4f\n',S(4,1),S(4,2),S(4,3),S(4,4))
% 三次紧压样条插值
T1=0:0.01:2;
T2=2.01:0.01:4;
T3=4.01:0.01:6;
T4=6.01:0.01:8;
D1=S(1,1)*(T1-t(1)).^3+S(1,2)*(T1-t(1)).^2+S(1,3).*(T1-t(1))+S(1,4);
D2=S(2,1)*(T2-t(2)).^3+S(2,2)*(T2-t(2)).^2+S(2,3).*(T2-t(2))+S(2,4);
D3=S(3,1)*(T3-t(3)).^3+S(3,2)*(T3-t(3)).^2+S(3,3).*(T3-t(3))+S(3,4);
D4=S(4,1)*(T4-t(4)).^3+S(4,2)*(T4-t(4)).^2+S(4,3).*(T4-t(4))+S(4,4);
T=[T1 T2 T3 T4];
D=[D1 D2 D3 D4];
plot(T,D,'LineWidth',1);
hold on;
grid on;
scatter(t,d,'red','filled');
for i=1:5
if i<5
text(t(i)+0.1,d(i)+30,num2str(d(i)))
else
text(t(i)-0.5,d(i)+30,num2str(d(i)))
end
end
legend('三次紧压样条曲线','原数据点','position',[0.25 0.8 0.1 0.1])
title('三次紧压样条插值','FontSize',15,'FontWeight','bold')
print('1','-dpng')