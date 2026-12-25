#include<stdio.h>
#include<string.h>
void daoxu(char *pa)
{
	int i,j,d;
	char *pb=pa;
	d=strlen(pa)-1;
	pb=pa+d;
	for(i=0;i<d/2;i++)
	{
		j=*(pa+i);
		*(pa+i)=*pb;
		*pb=j;
		pb--;
	}
}
void main()
{
	char a[30]={"123456789asdf"},*pa=a;
	daoxu(pa);
	printf("%s",a);
}