#include<stdio.h>
#include<math.h>
void main()
{
	float a,b,c;
	printf("请依次输入a,b,c\n");
	scanf("%d%d%d",&a,&b,&c);
	if(b*b<4*a*c)
		printf("该式无解!\n");
	else
		if(b*b==4*a*c)
			printf("该式存在唯一解：%.2f\n",-b/(2*a));
		else
			printf("该式存在两个解：x1=%.2f,x2=%.2f\n",(-b+sqrt(b*b-4*a*c))/(2*a),(-b-sqrt(b*b-4*a*c))/(2*a));
}