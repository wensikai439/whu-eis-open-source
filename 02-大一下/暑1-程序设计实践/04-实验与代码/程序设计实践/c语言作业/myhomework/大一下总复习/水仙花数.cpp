#include<stdio.h>
void main()
{
	int i,a1,a2,a3;
	for(i=100;i<1000;i++)
	{
		a1=i/100;//实际的百位上数字
	    a2=(i%100)/10;//实际的十位上数字
	    a3=i%10;//实际的个位上数字
		if(a1*a1*a1+a2*a2*a2+a3*a3*a3==i)
			printf("%d是水仙花数！\n",i);
	}
}