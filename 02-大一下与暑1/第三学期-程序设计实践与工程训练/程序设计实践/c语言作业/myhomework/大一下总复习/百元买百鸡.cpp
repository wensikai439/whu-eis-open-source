#include<stdio.h>
void main()
{
	int a,b,c;
		for(c=0;c<300;c+=3)
			for(b=0;b<=40;b++)
			{
				a=100-b-c;
		if(5*a+3*b+c/3==100&&a>=0)
			printf("买%d只公鸡，买%d只母鸡，买%d只小鸡\n",a,b,c);
			}
}