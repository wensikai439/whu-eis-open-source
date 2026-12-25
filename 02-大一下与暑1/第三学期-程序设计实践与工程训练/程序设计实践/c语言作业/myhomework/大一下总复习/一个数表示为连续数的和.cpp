#include<stdio.h>
void main()
{
	int a,i,j,k=1,sum,t=0;
	printf("请输入一个正整数:");
	scanf("%d",&a);
	for(k=1;k<=a/2+1;k++)//表示从k开始加
	for(i=k,sum=0;i<=a/2+1;i++)//表示从k一直加到a=sum时
	{
		sum+=i;
		if(a==sum)
		{
			t++;
			printf("\n");
			for(j=k;j<=i;j++)
				printf("%d ",j);
		}
	}
	if (t==0)//t表示分解方法个数
			printf("None!\n");
}