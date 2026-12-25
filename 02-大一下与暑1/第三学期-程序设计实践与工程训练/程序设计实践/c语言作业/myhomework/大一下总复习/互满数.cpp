#include<stdio.h>
int yueshuhe(int i)
{
   int j,sum=0;
		for(j=1;j<i;j++)
			if(i%j==0)
				sum+=j;
	   return sum;//求i除本身外的约数和sum
}
void main()
{
	int i,j;
	 for(i=1;i<30000;i++)
	 {
		 j=yueshuhe(i);//j为i的约数和
	     yueshuhe(j);//求j的约数和
		 if(yueshuhe(j)==i&&i<j)
			 printf("%d %d\n",i,j);
	 }
}