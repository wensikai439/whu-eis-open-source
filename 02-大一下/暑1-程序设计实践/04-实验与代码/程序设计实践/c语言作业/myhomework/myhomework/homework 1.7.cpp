#include<stdio.h>
int xunhuan(int a[],int n);
int n=1;
int xunhuan(int a[],int n)
{
	int max,min,i,j,g=0,b[4];
    for(i=0;i<3;i++)
	{
		 for(j=0;j<3-i;j++)
			 if(a[j]>=a[j+1])
			 {
				 g=a[j];
				 a[j]=a[j+1];
				 a[j+1]=g;//冒泡排序从小到大
			 }
	}
			 min=1000*a[0]+100*a[1]+10*a[2]+a[3];
			 max=1000*a[3]+100*a[2]+10*a[1]+a[0];
			 if(max-min==6174)
				 return n;
			 else 
			 {
				     b[0]=(max-min)/1000;//千位
					 b[1]=((max-min)%1000)/100;//百位
					 b[2]=(((max-min)%1000)%100)/10;//十位
					 b[3]=(((max-min)%1000)%100)%10;//个位
				 xunhuan(b,++n);
			 }
}
void main()
{
	int a[4],i;
	printf("请输入四位正整数：");
	for(i=0;i<4;i++)
	scanf("%d",&a[i]);
	printf("%d\n",xunhuan(a,n));
}