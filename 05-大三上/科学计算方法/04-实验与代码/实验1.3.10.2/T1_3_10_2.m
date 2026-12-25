clc
clear
close all;
n=1:10;
x=1*(1/2).^n;
r=0.994*(1/2).^n;
p1=zeros(1,11);
p1(1)=1;p1(2)=0.497;
for i=3:11
    p1(i)=3/2*p1(i-1)-1/2*p1(i-2);
end
p=p1(1,2:11);
q1=zeros(1,11);
q1(1)=1;q1(2)=0.497;
for k=3:11
    q1(k)=5/2*q1(k-1)-q1(k-2);
end
q=q1(1,2:11);
name={'n','x_n','r_n','p_n','q_n'};
m=zeros(11,5);
m=[name;num2cell([n' x' r' p' q'])];
name1={'n','|x_n-r_n|','|x_n-p_n|','|x_n-q_n|'};
m1=zeros(11,4);
Ex=abs(x-r);
Ep=abs(x-p);
Eq=abs(x-q);
m1=[name1;num2cell([n' Ex' Ep' Eq'])];

figure(1);
scatter(n,Ex,'red','filled')
title('稳定递减的误差序列|x_n-r_n|','FontSize',15,'FontWeight','bold')
xlabel('n','FontSize',15,'FontWeight','bold')
ylabel('|x_n-r_n|','Rotation',0,'Position',[2 3.2e-03],'FontSize',15,'FontWeight','bold')
grid on;
print('1','-dpng')


figure(2);
scatter(n,Ep,'red','filled')
title('稳定的误差序列|x_n-p_n|','FontSize',15,'FontWeight','bold')
xlabel('n','FontSize',15,'FontWeight','bold')
ylabel('|x_n-p_n|','Rotation',0,'Position',[2 5.7e-03],'FontSize',15,'FontWeight','bold')
grid on;
print('2','-dpng')

figure(3);
scatter(n,Eq,'red','filled')
title('不稳定的误差序列|x_n-q_n|','FontSize',15,'FontWeight','bold')
xlabel('n','FontSize',15,'FontWeight','bold')
ylabel('|x_n-q_n|','Rotation',0,'Position',[2 2.3],'FontSize',15,'FontWeight','bold')
grid on;
print('3','-dpng')
