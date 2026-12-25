#include<stdio.h>
void main()
{
	int a[10]={10,15,20,25,30,35,40,45,50,55},b,high=9,low=0;
	printf("请输入所要查找的数字:");
	scanf("%d",&b);
	while(low<=high)
	{
	if(a[(high+low)/2]==b)
	{
		printf("第%d个数字为%d\n",(high+low)/2+1,b);
		break;
	}
	else if(a[(high+low)/2]>b)
		high=(high+low)/2-1;
	else
		low=(high+low)/2+1;
	}
	if(low>high)
		printf("Not Find!\n");
}