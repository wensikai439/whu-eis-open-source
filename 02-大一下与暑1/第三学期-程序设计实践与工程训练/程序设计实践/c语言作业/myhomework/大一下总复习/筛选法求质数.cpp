#include<stdio.h>
#define X 100
int xunhuan(int a[],int j);
int xunhuan(int a[],int j)
{
	int i;
	for(i=0;i<X;i++)
		if(a[i]%j==0&&a[i]!=j)
			a[i]=0;//j的倍数写为0
		else
			;
	for(i=0;i<X;i++)
	{
		if(a[i]%j!=0&&a[i]>j)
		{
			j=a[i];
		break;
		}//第一个无法除尽因数j(此时为2)的数做下一个因数j
	}
	if(j!=97)
		xunhuan(a,j);
	return j;
}
void main()
{
	int i,a[X]={2},j=2;
	for(i=1;i<X;i++)
		a[i]+=a[i-1]+1;
	xunhuan(a,j);
	for(i=0;i<X;i++)
		if(a[i]!=0)
	printf("%d\n",a[i]);
}