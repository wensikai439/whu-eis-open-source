#include<stdio.h>
#define X 30
int jieguo(char str,int a,int b)
{
	int sum=0;
	switch(str)
	{
		case '+':sum=a+b;break;
	    case '-':sum=a-b;break;
		case '*':sum=a*b;break;
	    case '/':sum=a/b;break;
		case '%':sum=a%b;break;
	}
	return sum;
}
int FindOp(char str[],int nLen)
{
	for(nLen=0;str[nLen]!='\0';nLen++)
		if(str[nLen]<48||str[nLen]>57)
		{
			printf("操作符下标为%d\n",nLen);
	        return nLen;
		}
}
int FindDigitals(char str[],int nLen,int nStart,int nEnd)
{
	int a=0,b=0;
	for(nStart=0;nStart<nLen;nStart++)
	{
		a*=10;
		a=a+str[nStart]-'0';
	}
	nEnd=nStart-1;
	printf("第一个数字为：%d  ",a);
	for(nStart=nLen+1;str[nStart]!='\0';nStart++)
	{
		b*=10;
		b=b+str[nStart]-'0';
	}
	printf("第二个数字为：%d",b);
	printf("\n%d%c%d=%d\n",a,str[nLen],b,jieguo(str[nLen],a,b));
	return 0;
}
void main()
{
	char str[X],nLen=0;
	int nStart=0,nEnd=0;
	gets(str);
	FindDigitals(str,FindOp(str,nLen),nStart,nEnd);
}