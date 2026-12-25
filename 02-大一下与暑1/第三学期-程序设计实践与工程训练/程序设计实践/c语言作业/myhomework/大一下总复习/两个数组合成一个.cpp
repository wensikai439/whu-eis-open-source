#include<stdio.h>
void main()
{
	char a[20]={"I love"},b[20]={" the world"};
	int i;
	for(i=0;i<16;i++)
		if(a[i]=='\0')
		{
			a[i]=b[i-6];
			a[i+1]='\0';
		}
		printf("%s",a);
}