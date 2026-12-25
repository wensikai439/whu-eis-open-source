#include<stdio.h>
struct haze 
	{
		char name[10];
		int pm[24];
		float average;
	}city1,city2;
float hazeaverage(struct haze city[])
{
	int i,sum=0;
	for(i=0;i<24;i++)
		sum+=city->pm[i];
	city->average=sum/24.0;
	return sum/24.0;
}
void main()
{
	int i;
	 printf("请输入第一个城市名：");
	 scanf("%s",&city1.name);
	 printf("请输入0到23时的pm2.5的值\n");
	 for(i=0;i<24;i++)
		 scanf("%d",&city1.pm[i]);
	 printf("%f\n", hazeaverage(&city1));

	  printf("请输入第二个城市名：");
	 scanf("%s",&city2.name);
	 printf("请输入0到23时的pm2.5的值\n");
	 for(i=0;i<24;i++)
		 scanf("%d",&city2.pm);
	 printf("%f\n", hazeaverage(&city2));

	 if(hazeaverage(&city1)>hazeaverage(&city2))
		 printf("pm2.5最高为：%s %f",city1.name,city1.average);
	 else
		 printf("pm2.5最高为：%s %f",city2.name,city2.average);
}