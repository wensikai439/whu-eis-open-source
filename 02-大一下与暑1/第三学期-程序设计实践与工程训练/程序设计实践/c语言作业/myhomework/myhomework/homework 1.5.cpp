#include<stdio.h>
void xunhuan(int a[],int m,int n);
void xunhuan(int a[],int m,int n)
{
	int j=0;
	if(n==1)
		printf("第%d个人退出\n",a[0]);//只剩一个人时输出
	else
	{
		j=m%n;
		if(j==0)
		{
		printf("第%d个人退出\n",a[n-1]);
		a[n-1]=0;//求余数为零时，最后一个人退出
		}
		else
		{
	    printf("第%d个人退出\n",a[j-1]);
	    a[j-1]=0;
		}//求余数，余数即为退出的数组中对应的数字
	}
	for(j=0;j<n;j++)
		if(a[j]!=0||a[j]>n)
		;
		else
		{
			a[j]=a[j+1];
			a[j+1]=0;
		}//退出一个人后，重新排列
	n-=1;
	xunhuan(a,m,n);
}
void main()
{
	int a[20]={1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20},i,m,n,j;
	printf("请输入第m个退出:\n");
	scanf("%d",&m);
	printf("请输入人数n:\n");
	scanf("%d",&n);
	xunhuan(a,m,n);  
}