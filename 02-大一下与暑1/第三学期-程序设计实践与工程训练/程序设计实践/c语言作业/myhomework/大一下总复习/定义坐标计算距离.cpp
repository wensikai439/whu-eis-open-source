#include<stdio.h>
#include<math.h>
struct Point
	{
		float x;
		float y;
	};
float zhixianjuli(struct Point *d1,struct Point *d2);
float manhadunjuli(struct Point *d1,struct Point *d2);

float zhixianjuli(struct Point *d1,struct Point *d2)
{
	float s;
	s=sqrt ((d1->x-d2->x)*(d1->x-d2->x)+(d1->y-d2->y)*(d1->y-d2->y));
	printf("这两点的直线距离为%f\n",s);
	return 0;
}
float manhadunjuli(struct Point *d1,struct Point *d2)
{
	float s;
	s=fabs(d1->x-d2->x)+fabs(d1->y-d2->y);
	printf("这两点的曼哈顿距离为%f\n",s);
	return 0;
}
void main()
{
	struct Point dian1,dian2;
	printf("请输入第一个点的横纵坐标：");
	scanf("%f%f",&dian1.x,&dian1.y);
	printf("请输入第二个点的横纵坐标：");
	scanf("%f%f",&dian2.x,&dian2.y);
	zhixianjuli(&dian1,&dian2);
	manhadunjuli(&dian1,&dian2);
}
