#include<stdio.h>
void main()
{
	char a[30]={"I love the world"};
	char b[15],k=7,n=9,i;
	for(i=0;i<n;i++)
		b[i]=a[i+k];
	b[i+1]=a[k-1]='\0';
	printf("%s\n%s",a,b);//从a的第7个字符开始取出，取出其后9个字符
}