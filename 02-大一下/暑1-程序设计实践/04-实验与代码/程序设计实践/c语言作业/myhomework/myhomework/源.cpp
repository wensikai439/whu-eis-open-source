#include<stdio.h>
int paixu(int a[])
{

}
int xunhuan(int a[],int m,int n)
{
	int i,j=0,b[20];
	if(n==1)
		printf("第%d个人退出\n",a[n-1]);
	else
		if(n!=0)
	{
		    j=m%n;
			if(n>=m)
			{
		printf("第%d个人退出\n",a[m-1]);
		a[m-1]=0;
			}
			else
			{
				printf("第%d个人退出\n",a[j-1]);
		             a[j-1]=0;
			}
		for(j=0;j<n;j++)
			if(a[j]==0)
			{
				a[j]=a[j+1];
				a[j+1]=0;
			}
	      paixu(a);//重新排列
	n-=1;
	xunhuan(a,m,n);
	return 0;
		}
		else
			return 0;
}
void main()
{
	int a[20]={1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20},i,m=0,n;
	printf("请输入第m个人退出：");
	scanf("%d",&m);
	printf("请输入共n个人：");
	scanf("%d",&n);
	xunhuan(a,m,n);
}