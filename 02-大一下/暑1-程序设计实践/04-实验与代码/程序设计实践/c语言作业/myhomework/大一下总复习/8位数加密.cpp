#include<stdio.h>
void main()
{
	char a[9],i,b[9];
	printf("请输入8位数密码:");
	scanf("%s",a);
	for(i=0;i<8;i++)
	{
		a[i]=(a[i]-48+5)%10;//char转换为int
		if(i<=4)
			b[i+3]=a[i];
		else
			b[i-5]=a[i];
	}
	for(i=7;i>=0;i--)
		printf("%d\n",b[i]);

}