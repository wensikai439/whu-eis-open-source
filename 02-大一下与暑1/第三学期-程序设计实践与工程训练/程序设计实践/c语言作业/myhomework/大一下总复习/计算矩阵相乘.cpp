#include<stdio.h>
void main()
{
	int c[12],d,e,f,g,i;
	int a[3][4]={1,2,3,4,5,6,7,8,9,10,11,12};
	int b[4][3]={12,11,10,9,8,7,6,5,4,3,2,1};
	
			for(d=0,g=0;d<3&&g<3;d++,g++)
			{
				for(e=0,f=0;e<4&&f<4;e++,f++)
				{
					static int i=0;
					c[i]=a[d][e]*b[f][g];
					i++;
				}
			}
	for(i=0;i<12;i++)
		printf("%d\n",c[i]);
}