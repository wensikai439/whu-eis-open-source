#include<stdio.h>
#define X 10
void hannuota(int a,char x,char y,char z);//将n块经过y从x移动到z
void move(int a,char x,char y);//第a块从x移动到y
void main()
{
	hannuota(X,'A','B','C');
}
void hannuota(int a,char x,char y,char z)
{
	if(a==1)
		move(a,x,z);
	else
	{
		hannuota(a-1,x,z,y);
		move(a,x,z);
		hannuota(a-1,y,x,z);
	}
}
void move(int a,char x,char y)
{
	printf("第%d块：%c->%c\n",a,x,y);
}