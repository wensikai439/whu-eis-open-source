clc
clear
close all;
format short
v=[0 0 0;1 0 0;1 1 0;0 1 0;0 0 1;1 0 1;1 1 1;0 1 1]';
R_y=[cos(pi/6) 0 sin(pi/6);0 1 0;-sin(pi/6) 0 cos(pi/6)];
v_y=R_y*v;
R_z=[cos(pi/4) -sin(pi/4) 0;sin(pi/4) cos(pi/4) 0;0 0 1];
name={'X';'Y';'Z'};
v_final=R_z*v_y;
m=[name num2cell(v_final)];

figure(1);
plot3(v(1,1:4), v(2,1:4), v(3,1:4), 'b-');
hold on;
plot3(v(1,5:8), v(2,5:8), v(3,5:8), 'b-');
plot3([v(1,1) v(1,4)],[v(2,1) v(2,4)],[v(3,1) v(3,4)], 'b-');
plot3([v(1,5) v(1,8)],[v(2,5) v(2,8)],[v(3,5) v(3,8)], 'b-');
plot3([v(1,1) v(1,5)],[v(2,1) v(2,5)],[v(3,1) v(3,5)], 'b-');
plot3([v(1,2) v(1,6)],[v(2,2) v(2,6)],[v(3,2) v(3,6)], 'b-');
plot3([v(1,3) v(1,7)],[v(2,3) v(2,7)],[v(3,3) v(3,7)], 'b-');
plot3([v(1,4) v(1,8)],[v(2,4) v(2,8)],[v(3,4) v(3,8)], 'b-');
xlabel('X');
ylabel('Y');
zlabel('Z');
axis equal;
grid on;
title('单位立方体','FontSize',15,'FontWeight','bold')
print('1','-dpng')

figure(2);
plot3(v_y(1,1:4), v_y(2,1:4), v_y(3,1:4), 'b-');
hold on;
plot3(v_y(1,5:8), v_y(2,5:8), v_y(3,5:8), 'b-');
plot3([v_y(1,1) v_y(1,4)],[v_y(2,1) v_y(2,4)],[v_y(3,1) v_y(3,4)], 'b-');
plot3([v_y(1,5) v_y(1,8)],[v_y(2,5) v_y(2,8)],[v_y(3,5) v_y(3,8)], 'b-');
plot3([v_y(1,1) v_y(1,5)],[v_y(2,1) v_y(2,5)],[v_y(3,1) v_y(3,5)], 'b-');
plot3([v_y(1,2) v_y(1,6)],[v_y(2,2) v_y(2,6)],[v_y(3,2) v_y(3,6)], 'b-');
plot3([v_y(1,3) v_y(1,7)],[v_y(2,3) v_y(2,7)],[v_y(3,3) v_y(3,7)], 'b-');
plot3([v_y(1,4) v_y(1,8)],[v_y(2,4) v_y(2,8)],[v_y(3,4) v_y(3,8)], 'b-');
xlabel('X');
ylabel('Y');
zlabel('Z');
axis equal;
grid on;
title('绕y轴旋转pi/6后的单位立方体','FontSize',15,'FontWeight','bold')
print('2','-dpng')

figure(3);
plot3(v_final(1,1:4), v_final(2,1:4), v_final(3,1:4), 'b-');
hold on;
plot3(v_final(1,5:8), v_final(2,5:8), v_final(3,5:8), 'b-');
plot3([v_final(1,1) v_final(1,4)],[v_final(2,1) v_final(2,4)],[v_final(3,1) v_final(3,4)], 'b-');
plot3([v_final(1,5) v_final(1,8)],[v_final(2,5) v_final(2,8)],[v_final(3,5) v_final(3,8)], 'b-');
plot3([v_final(1,1) v_final(1,5)],[v_final(2,1) v_final(2,5)],[v_final(3,1) v_final(3,5)], 'b-');
plot3([v_final(1,2) v_final(1,6)],[v_final(2,2) v_final(2,6)],[v_final(3,2) v_final(3,6)], 'b-');
plot3([v_final(1,3) v_final(1,7)],[v_final(2,3) v_final(2,7)],[v_final(3,3) v_final(3,7)], 'b-');
plot3([v_final(1,4) v_final(1,8)],[v_final(2,4) v_final(2,8)],[v_final(3,4) v_final(3,8)], 'b-');
xlabel('X');
ylabel('Y');
zlabel('Z');
axis equal;
grid on;
title('绕y轴旋转pi/6，绕z轴旋转pi/4后的单位立方体','FontSize',15,'FontWeight','bold')
print('3','-dpng')
