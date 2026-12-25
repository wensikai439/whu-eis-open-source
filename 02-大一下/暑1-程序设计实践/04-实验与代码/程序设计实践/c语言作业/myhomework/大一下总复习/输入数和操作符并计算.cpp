#include<stdio.h>
void main()
{
	char c;
	float a=0,b=0,s=0;
	printf("请输入两个数和操作符：");
	scanf("%f%c%f",&a,&c,&b);
	switch (c)
	{
	case '+':s=a+b;break;
	case '-':s=a-b;break;
	case '*':s=a*b;break;
	case '/':s=a/b;break;
	default:
		printf("错误！");
	}
	printf("%f%c%f=%f\n",a,c,b,s);
}