#include<stdio.h>

int hanshuleijiashuchu(int i);

int hanshuleijiashuchu(int i)
{	
	static int b=0;
	if(i==10)
		printf("函数已被调用了10次！");
	else
	{
	i++;
	b++;
    printf("第%d次输出的值为%d\n",b,b);
	hanshuleijiashuchu(i);
	}
	return 0;

}
void main()
{
	int a=0,b=0;
	hanshuleijiashuchu(a);
	printf("\n%d\n",b);
}