#include<stdio.h>
void main()
{
	char zf[20],i;
	gets(zf);
	for(i=0;i<20;i++)
	{
	if((zf[i]>='0'&&zf[i]<='9')||(zf[i]>='a'&&zf[i]<='z')
		||(zf[i]>='A'&&zf[i]<='Z'))
		;
	else
		zf[i]='!';
	}
	for(i=0;i<20;i++)
		if(zf[i]!='!')
			printf("%c",zf[i]);
}