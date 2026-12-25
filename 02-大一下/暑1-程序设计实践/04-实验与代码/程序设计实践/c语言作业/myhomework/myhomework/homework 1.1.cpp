#include<stdio.h>
float hazeaverage(struct haze *hz);
float hazemax(struct haze *c1,struct haze *c2);
struct haze
{
	char name[10];
	int pm[24];
	float aver;
};

float hazeaverage(struct haze *hz)
{
	int sum=0,i;
	for(i=0;i<24;i++)
		sum+=hz->pm[i];
	return sum/24;//返回平均值
}

float hazemax(struct haze *c1,struct haze *c2)
{
	if((c1->aver)>=(c2->aver))
		printf("%s pm2.5 %f",c1->name,c1->aver);
	else
		printf("%s pm2.5 %f",c2->name,c2->aver);
	return 0;
}

void main()
{
	int i;
	float max;
	struct haze city1,city2;
	printf("请输入城市名和0到23时的pm2.5的值：\n");
	scanf("%s",&city1.name);
	for(i=0;i<24;i++)
		scanf("%d",&city1.pm[i]);
	city1.aver=hazeaverage(&city1);//c1为第一个城市pm2.5均值

	printf("请输入城市名和0到23时的pm2.5的值：\n");
	scanf("%s",&city2.name);
	for(i=0;i<24;i++)
		scanf("%d",&city2.pm[i]);
	city2.aver=hazeaverage(&city2);//c2为第二个城市pm2.5均值

	printf("%f\n%f",city1.aver,city2.aver);
	printf("\n");
	hazemax(&city1,&city2);
	printf("\n");
}