#include<stdio.h>
#define X 6
void Sort(int array[],int nLen)
{
	int i,j,s=0;
	for(i=0;i<nLen;i++)
	for(j=0;j<nLen-1-i;j++)
		if(array[j]>array[j+1])
		{
			s=array[j];
			array[j]=array[j+1];
			array[j+1]=s;
		}
}
int UniqueArray(int array[],int nLen)
{
	int i,j;
	for(i=0;i<nLen-1;i++)
		for(j=i+1;j<nLen;j++)
			if(array[i]==array[j])
				array[j]=0;
	return 0;
}
void main()
{
	int a[X]={5,3,2,4,3,6},i;
	Sort(a,X);
	UniqueArray(a,X);
	for(i=0;i<X;i++)
		if(a[i]!=0)
			printf("%d",a[i]);
}