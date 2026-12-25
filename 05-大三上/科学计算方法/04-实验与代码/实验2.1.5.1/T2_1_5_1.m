clc
clear
close all;
p(1)=0;
for k=1:20
    p(k+1)=sqrt((((-2)/p(k)+1)/p(k)+2)/p(k)+3);
    err=abs(p(k+1)-p(k));
    if(err<1e-12)
        n=k;
        P=p(k+1);
        fprintf('迭代%d次\n函数g(x)的不动点近似值为%.12f\n',n,P)
        break;
    end
    if k==20
        disp('迭代20次内不存在')
    end
end
x=-2:0.001:2.5;
g=x.^5-3*x.^3-2*x.^2+2;
plot(x,g,'r',x,x,'b','LineWidth',1)
grid on;
hold on;
scatter(x(x==g), g(g==x), 'r', 'filled')
scatter(0.618033988749895,0.618033988749895^5-3*0.618033988749895^3-2*0.618033988749895^2+2,'r', 'filled')
scatter(-1.618033988749895,(-1.618033988749895)^5-3*(-1.618033988749895)^3-2*(-1.618033988749895)^2+2,'r', 'filled')
legend('y=g(x)','y=x','不动点')
text(1.6,5,'(2.000,2.000)')
text(0.218,5,'(0.618,0.618)')
text(-1.818,-5,'(-1.618,-1.618)')
xlabel('x','FontSize',15,'FontWeight','bold')
ylabel('y','Rotation',0,'FontSize',15,'FontWeight','bold')
title('函数g(x)=x^5-3*x^3-2*x^2+2与y=x的函数图像','FontSize',15,'FontWeight','bold')
print('1','-dpng')