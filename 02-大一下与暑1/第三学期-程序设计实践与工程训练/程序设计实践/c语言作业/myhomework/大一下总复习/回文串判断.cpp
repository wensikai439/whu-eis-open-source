#include<stdio.h>
#include<string.h>
void main()
{
	char a[30];
	int i,d;
	printf("请输入一串字符:");
	scanf("%s",a);
	d=strlen(a)-1;
	for(i=0;i<d;i++)
		if(a[i]!=a[d])
			break;
		else
		{
			d--;
		if((d-i)<=1)
			printf("回文串！");
		else
			printf("非回文串！");
		}
}