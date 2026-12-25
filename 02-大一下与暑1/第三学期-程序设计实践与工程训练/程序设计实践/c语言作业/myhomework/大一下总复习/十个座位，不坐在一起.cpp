#include<stdio.h>
void main()
{
	int i,j,sum=0;
	for(i=0;i<10;i++)
		for(j=0;j<10;j++)
			if(i==j)
				continue;
			else if(i-j==1||i-j==-1||i-j==9||i-j==-9)
				sum++;
	printf("共有%d种坐法\n",90-sum);
}