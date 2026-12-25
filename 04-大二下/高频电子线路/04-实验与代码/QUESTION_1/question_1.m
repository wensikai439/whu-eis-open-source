
 x=-8:0.01:8;
 y1=2./sqrt((2-x.^2).^2+4*x.^2);
 y2=1./sqrt((1.25-x.^2).^2+4*x.^2);
 y3=3./sqrt((3.25-x.^2).^2+4*x.^2);
 y4=6./sqrt((10-x.^2).^2+4*x.^2);
%y1=sqrt(2*abs(x)-x.^2);
%y2=asin(abs(x)-1)-pi/2;
plot(x,y1,'r',x,y2,'b',x,y3,'g',x,y4,'c');
legend('n=1','n=0.5','n=1.5','n=3');
xlabel('f');
ylabel('a');
grid