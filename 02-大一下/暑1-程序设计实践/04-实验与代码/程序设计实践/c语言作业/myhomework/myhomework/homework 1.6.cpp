#include<stdio.h>
int xunhuanjia(int n,int sum);

int xunhuanjia(int n,int sum)
{
	int i;
	if(n==1)
	{
		sum+=1;
		n-=1;//一直加到只有1
	}
	else
	{
		for(i=1;i<=n;i++)
			sum+=i;//计算1+2+3+……+n
	         n-=1;//下一个计算1+2+3+……+（n-1）
	}
	if(n==0)
		return sum;
	else
	xunhuanjia(n,sum);
}

void main()
{
	int n,sum=0;
	printf("请输入n:");
	scanf("%d",&n);
	printf("结果为:%d\n",xunhuanjia(n,sum));
}