#include<stdio.h>
void main()
{
	int i,a,b[10]={2,3,5,7,11,13,17,19,23,29},c;
	printf("请输入一个正整数:");
	scanf("%d",&a);
	c=a;
	for(i=0;i<10;i++)
		while(a%b[i]==0)
		{
			a/=b[i];
			printf("%d",b[i]);
			if(a>=b[i])
				printf("*");
			else
				printf("=%d\0",c);
		}
}