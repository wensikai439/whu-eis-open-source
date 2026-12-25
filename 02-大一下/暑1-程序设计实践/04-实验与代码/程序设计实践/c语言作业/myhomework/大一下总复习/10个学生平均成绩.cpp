#include<stdio.h>
#define X 10
void main()
{
	int a[X+1],i,sum=0;
	for(i=0;i<X;)
	{
		printf("请输入第%d位学生成绩:",i+1);
		scanf("%d",&a[i]);
		if(a[i]>=0&&a[i]<=100)	
			sum+=a[i],i++;
		else
			printf("输入错误，请重新输入该生成绩！");
		continue;
	}
	printf("平均成绩为:%d\n",sum/X);
}