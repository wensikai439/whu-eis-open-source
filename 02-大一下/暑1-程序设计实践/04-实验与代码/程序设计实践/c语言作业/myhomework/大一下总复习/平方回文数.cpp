#include<stdio.h>
void main()
{
	int i,a1,a2,a3,s;
	for(i=1;i<=32;i++)
	{
		s=i*i;//某数的平方
		a1=s/100;//百位数
		a2=(s%100)/10;//十位数
		a3=s%10;//个位数
		if(a1==a3)
			printf("%d的平方%d为平方回文数\n",i,s);
	}
}