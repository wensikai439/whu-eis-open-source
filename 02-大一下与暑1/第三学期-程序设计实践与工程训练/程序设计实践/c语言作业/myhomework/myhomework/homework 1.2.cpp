#include<stdio.h>
int runnian(struct date *today);
int pingnian(struct date *today);
struct date
{
	int year;
	int month;
	int day;
};
int runnian(struct date *today)
{
	int sum=0;
	switch(today->month)
	{
		case 1:sum+=today->day;break;
		case 2:sum+=31+today->day;break;
		case 3:sum+=31+29+today->day;break;
		case 4:sum+=31+29+31+today->day;break;
		case 5:sum+=31+29+31+30+today->day;break;
		case 6:sum+=31+29+31+30+31+today->day;break;
		case 7:sum+=31+29+31+30+31+30+today->day;break;
		case 8:sum+=31+29+31+30+31+30+31+today->day;break;
		case 9:sum+=31+29+31+30+31+30+31+31+today->day;break;
		case 10:sum+=31+29+31+30+31+30+31+31+30+today->day;break;
		case 11:sum+=31+29+31+30+31+30+31+31+30+31+today->day;break;
		case 12:sum+=31+29+31+30+31+30+31+31+30+31+30+today->day;break;
		default :printf("错误！");
	}
	return sum/7;
}
int pingnian(struct date *today)
{
	int sum=0;
	switch(today->month)
	{
		case 1:sum+=today->day;break;
		case 2:sum+=31+today->day;break;
		case 3:sum+=31+28+today->day;break;
		case 4:sum+=31+28+31+today->day;break;
		case 5:sum+=31+28+31+30+today->day;break;
		case 6:sum+=31+28+31+30+31+today->day;break;
		case 7:sum+=31+28+31+30+31+30+today->day;break;
		case 8:sum+=31+28+31+30+31+30+31+today->day;break;
		case 9:sum+=31+28+31+30+31+30+31+31+today->day;break;
		case 10:sum+=31+28+31+30+31+30+31+31+30+today->day;break;
		case 11:sum+=31+28+31+30+31+30+31+31+30+31+today->day;break;
		case 12:sum+=31+28+31+30+31+30+31+31+30+31+30+today->day;break;
		default :printf("错误！");
	}
	return sum/7;
}
void main()
{
	struct date today;
	printf("请输入年月日：\n");
	scanf("%d%d%d",&today.year,&today.month,&today.day);
	if((today.year%4==0&&today.year%100!=0)||today.year%400==0)
	printf("%d年%d月%d日是第%d周\n",today.year,today.month,today.day,runnian(&today));
	else
	printf("%d年%d月%d日是第%d周\n",today.year,today.month,today.day,pingnian(&today));
}