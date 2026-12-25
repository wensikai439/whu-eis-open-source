#include<stdio.h>	
int b=0;
int hanshuleijiashuchu(int i);

int hanshuleijiashuchu(int i)
{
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
	int a=0;
	hanshuleijiashuchu(a);
	printf("\n%d\n",b);
}