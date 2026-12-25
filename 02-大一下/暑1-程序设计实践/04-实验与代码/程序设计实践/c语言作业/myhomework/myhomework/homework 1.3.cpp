#include<stdio.h>
void sort(int a,int b);
void psortF(int *pa,int *pb);
void psortT(int *pa,int *pb);
void asort(int arr[],int len);

void sort(int a,int b)
{
	int i;
	if(a>=b)
	{
		i=a;
		a=b;
		b=i;//小数在前
	}
	printf("%d %d\n",a,b);
}
void psortF(int *pa,int *pb)
{
	int i;
	if(*pa>=*pb)
	{
		i=*pa;
		*pa=*pb;
		*pa=i;
	}
	printf("%d %d\n",*pa,*pb);//形参改变，实参未变
}
void psortT(int *pa,int *pb)
{
	int i;
	if(*pa>=*pb)
	{
		i=*pa;
		pa=pb;
		pb=&i;
	}
	printf("%d %d\n",*pa,*pb);//形参指向的数据变了，用纸指原画
}
void asort(int arr[],int len)
{
	int i;
	if(arr[0]>=arr[1])
	{
			i=arr[0];
			arr[0]=arr[1];
			arr[1]=i;
	}
	printf("%d %d\n",arr[0],arr[1]);
}


void main()
{
	int a=0,b=2,*pa,*pb,c[2];
	scanf("%d%d",&a,&b);
	pa=&a;
	pb=&b;
	c[0]=a;
	c[1]=b;
	sort(a,b);
	psortF(pa,pb);
	psortT(pa,pb);
	asort(c,2);
}