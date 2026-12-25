#include<stdio.h>
#define X 5
void main()
{
	int a[X],i,j,gd,sum=0;
	for(i=0;i<X;i++)
	{
		printf("请输入第%d位评委打分:",i+1);
		scanf("%d",&a[i]);
	}
	for(i=0;i<X-1;i++)//共移动X-1个人
		for(j=0;j<X-1-i;j++)//第几个人比较k次
			if(a[j]>a[j+1])
			{
				gd=a[j];
				a[j]=a[j+1];
				a[j+1]=gd;
			}
			for(i=1;i<=X-2;i++)
				sum+=a[i];
			printf("最后得分是:%.2f分\n",sum/float(X-2));
}