#include<stdio.h>
void main()
{
	int a,b,c,d,e,f;
	for(a=0;a<2;a++)
		for(b=0;b<2;b++)
			for(c=0;c<2;c++)
				for(d=0;d<2;d++)
					for(e=0;e<2;e++)
						for(f=0;f<2;f++)
						{
							if((a||b)+((a&&e)||(a&&f)||(e&&f))+(!(a&&d))+
								((b&&c)||(!b&&!c))+((c&&!d)||(d&&!c))+(d||(!d&&!e))==6)
									printf(" A:%d\n B:%d\n C:%d\n D:%d\n E:%d\n F:%d\n",a,b,c,d,e,f);
							else
							continue;
						}
		
}