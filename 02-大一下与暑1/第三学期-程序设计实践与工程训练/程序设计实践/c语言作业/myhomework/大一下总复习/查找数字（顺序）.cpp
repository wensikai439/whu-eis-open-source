#include<stdio.h>
void main()
{
	int a[10]={54,95,86,74,52,41,57,48,65,23},i,b=0;
	printf("请输入所要查找的数字:");
	scanf("%d",&b);
	for(i=0;i<10;i++)
		if(a[i]==b)
		{
			printf("第%d个数字为%d\n",i+1,b);
		break;
		}
	if(i==10)
		printf("Not Find!\n");
}