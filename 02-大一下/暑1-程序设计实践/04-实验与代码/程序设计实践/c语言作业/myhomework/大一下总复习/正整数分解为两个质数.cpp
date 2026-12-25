#include<stdio.h>
void main()
{
	int i,j,a,b=0;
	printf("请输入一个偶数:");
	scanf("%d",&a);
	for(i=2;i<=a;i++)
		for(j=2;j<=i;j++)
			if(i%j==0&&j<i) 
				break;
			else if((a-i)%j==0&&j<(a-i))
				break;
			else
				if(j>=i)
				printf("%d %d\n",i,a-i);

	
}