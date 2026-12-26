#include "ti_msp_dl_config.h"
#include "oled_spi.h"
#include <stdio.h>
#include <string.h>
// 类似这种拿来存图片的数组最好前面加个const定义成常量，尽量不要存为变量

struct Alarm{
	int hour,mimute,second;
	bool on;
}My_Alarm[4];
int page=1;
bool calarm=false;

uint32_t clk_hz = 32e+06; 

int year=2024,month=2,day=23;
int hour=14,minute=48,second=30;
int weekday=1;
bool ampm=false;


int mode=1;

bool mode_flag[10]={false};//用来确定是不是可以弄showtime

uint8_t key_num = 0;

int cursor=0;//光标位置

int cyear,cmonth,cday;
int chour,cminute,csecond;
bool cflag=false;//去锁定改变的时间
bool campm=false;//用于确定是am还是pm

#define  ADDRESS	(0x8000)		
int data[32];
bool has_save=false;

void Save(){
	  has_save=true;
	  
	  memset(data,0,sizeof(data));
	  data[0]=year,data[1]=month,data[2]=day;
	  data[3]=hour,data[4]=minute,data[5]=second;
	  data[6]=My_Alarm[1].hour,data[7]=My_Alarm[2].hour,data[8]=My_Alarm[3].hour;
	  data[9]=My_Alarm[1].mimute,data[10]=My_Alarm[2].mimute,data[11]=My_Alarm[3].mimute;
	  data[12]=My_Alarm[1].second,data[13]=My_Alarm[2].second,data[14]=My_Alarm[3].second;
	  data[15]=My_Alarm[1].on,data[16]=My_Alarm[2].on,data[17]=My_Alarm[3].on;
	  data[18]=has_save;
	  
	
   	DL_FlashCTL_unprotectSector( FLASHCTL, ADDRESS, DL_FLASHCTL_REGION_SELECT_MAIN);
		DL_FlashCTL_eraseMemoryFromRAM( FLASHCTL, ADDRESS, DL_FLASHCTL_COMMAND_SIZE_SECTOR);
	  for(int i=0;i<=17;i++)
	  {
			DL_FlashCTL_unprotectSector( FLASHCTL, ADDRESS, DL_FLASHCTL_REGION_SELECT_MAIN);
   		DL_FlashCTL_programMemoryFromRAM32(FLASHCTL, ADDRESS+8*i,data+i);
		}
		DL_FlashCTL_unprotectSector( FLASHCTL, ADDRESS, DL_FLASHCTL_REGION_SELECT_MAIN);
   	DL_FlashCTL_programMemoryFromRAM32(FLASHCTL, ADDRESS+8*18,data+18);
}
void Reknow() {
	 for(int i=0;i<=17;i++)
		 data[i]=*(int *)(ADDRESS+8*i);
	
	
    year = data[0], month = data[1], day = data[2];
    hour = data[3], minute = data[4], second = data[5];
    My_Alarm[1].hour = data[6], My_Alarm[2].hour = data[7], My_Alarm[3].hour = data[8];
    My_Alarm[1].mimute = data[9], My_Alarm[2].mimute = data[10], My_Alarm[3].mimute = data[11];
    My_Alarm[1].second = data[12], My_Alarm[2].second = data[13], My_Alarm[3].second = data[14];
    My_Alarm[1].on = data[15], My_Alarm[2].on = data[16], My_Alarm[3].on = data[17];
	  has_save=data[18];
}


void delay_ms(int x){
  delay_cycles(1.0 * clk_hz / 1000 * x);
}

int GetWeekday(int year, int month, int day) {
    if (month < 3) {
        year -= 1;
        month += 12;
    }
    int c = year / 100;
    int y = year - 100 * c;
    int w = c / 4 - 2 * c + y + y / 4 + (26 * (month + 1)) / 10 + day - 1;
    w = (w % 7 + 7) % 7;
    return w;
}


void UpdateTime() {
    // ????
    second++;
    if (second >= 60) {
        second = 0;
        minute++;
    }

    // ????
    if (minute >= 60) {
        minute = 0;
        hour++;
    }

    // ????
    if (hour >= 24) {
        hour = 0;
        day++;
    }

    // ????
    if ((month == 4 || month == 6 || month == 9 || month == 11) && day > 30) {
        day = 1;
        month++;
    } else if (month == 2) {
        if ((year % 4 == 0 && year % 100 != 0) || (year % 400 == 0)) {
            if (day > 29) {
                day = 1;
                month++;
            }
        } else {
            if (day > 28) {
                day = 1;
                month++;
            }
        }
    } else if (day > 31) {
        day = 1;
        month++;
    }

    // ????
    if (month > 12) {
        month = 1;
        year++;
    }

    // ?????
    weekday = GetWeekday(year, month, day);
		if(hour>=12) ampm=true;//pm
		else ampm=false;//am
}


void UpdateChange_first() {
    // ????
    if (csecond >= 60) {
        csecond = 0;
    }
		if(csecond<0){
			csecond+=60;
		}

    // ????
    if (cminute >= 60) {
        cminute = 0;
    }
		if(cminute<0){
			cminute+=60;
		}

    // ????
    if (chour >= 24) {
        chour = 0;
    }
		if(chour<0){
			chour+=24;
		}

    // ????
    if ((cmonth == 4 || cmonth == 6 || cmonth == 9 || cmonth == 11) && cday > 30) {
        cday = 1;
    } else if (cmonth == 2) {
        if ((cyear % 4 == 0 && cyear % 100 != 0) || (cyear % 400 == 0)) {
            if (cday > 29) {
                cday = 1;
            }
        } else {
            if (cday > 28) {
                cday = 1;
            }
        }
    } else if (cday > 31) {
        cday = 1;
    }
		
		if ((cmonth == 4 || cmonth == 6 || cmonth == 9 || cmonth == 11) && cday <= 0) {
        cday += 30;
    } else if (cmonth == 2) {
        if ((cyear % 4 == 0 && cyear % 100 != 0) || (cyear % 400 == 0)) {
            if (cday <=0) {
                cday +=29;
            }
        } else {
            if (cday <=0) {
                cday +=28;
            }
        }
    } else if (cday <=0) {
        cday += 31;
    }

    // ????
    if (cmonth > 12) {
        cmonth = 1;
    }
		else if(cmonth<=0)
		{
			cmonth+=12;
		}
		
		if(cyear<0)
		{
			cyear=0;
		}
		if(cyear>9999)
		{
			cyear=9999;
		}
}

void UpdateChange_second() {
    // ????
    if (csecond >= 60) {
        csecond = 0;
    }
		if(csecond<0){
			csecond+=60;
		}

    // ????
    if (cminute >= 60) {
        cminute = 0;
    }
		if(cminute<0){
			cminute+=60;
		}

    // ????
    if (chour >= 13) {
        chour = 0;
    }
		if(chour<0){
			chour+=13;
		}

    // ????
    if ((cmonth == 4 || cmonth == 6 || cmonth == 9 || cmonth == 11) && cday > 30) {
        cday = 1;
    } else if (cmonth == 2) {
        if ((cyear % 4 == 0 && cyear % 100 != 0) || (cyear % 400 == 0)) {
            if (cday > 29) {
                cday = 1;
            }
        } else {
            if (cday > 28) {
                cday = 1;
            }
        }
    } else if (cday > 31) {
        cday = 1;
    }
		
		if ((cmonth == 4 || cmonth == 6 || cmonth == 9 || cmonth == 11) && cday <= 0) {
        cday += 30;
    } else if (cmonth == 2) {
        if ((cyear % 4 == 0 && cyear % 100 != 0) || (cyear % 400 == 0)) {
            if (cday <=0) {
                cday +=29;
            }
        } else {
            if (cday <=0) {
                cday +=28;
            }
        }
    } else if (cday <=0) {
        cday += 31;
    }

    // ????
    if (cmonth > 12) {
        cmonth = 1;
    }
		else if(cmonth<=0)
		{
			cmonth+=12;
		}
		
		if(cyear<0)
		{
			cyear=0;
		}
		if(cyear>9999)
		{
			cyear=9999;
		}
}



void UpdateChange_Alarm() {
    // ????
    if (My_Alarm[page].second>= 60) {
        My_Alarm[page].second= 0;
    }
		if(My_Alarm[page].second<0){
			My_Alarm[page].second+=60;
		}

    // ????
    if (My_Alarm[page].mimute >= 60) {
        My_Alarm[page].mimute  = 0;
    }
		if(My_Alarm[page].mimute <0){
			My_Alarm[page].mimute +=60;
		}

    // ????
    if (My_Alarm[page].hour >= 24) {
        My_Alarm[page].hour = 0;
    }
		if(My_Alarm[page].hour<0){
			My_Alarm[page].hour+=24;
		}


}
void ShowTime(){
  	OLED_ShowCHinese(0, 0, 0);
    OLED_ShowCHinese(16, 0, 1);      //
    OLED_ShowCHinese(32, 0, 2); //
   	OLED_ShowCHinese(48, 0, 3);
	  OLED_ShowCHinese(64, 0, 4);
	
	  OLED_ShowNum(0, 2, year, 4, 14);
	  OLED_ShowCHinese(32,2,5);
	  OLED_ShowNum(32+16,2,month,2,14);
	  OLED_ShowCHinese(48+16,2,6);
	  OLED_ShowNum(80,2,day,2,14);
	  OLED_ShowCHinese(80+16,2,7);
	
	  OLED_ShowNum(0, 4, hour, 2, 14);
	  OLED_ShowCHinese(16,4,8);
	  OLED_ShowNum(32,4,minute,2,14);
	  OLED_ShowCHinese(48,4,9);
	  OLED_ShowNum(64,4,second,2,14);
	  OLED_ShowCHinese(80,4,10);
	  
		OLED_ShowCHinese(0,6,11);
		OLED_ShowCHinese(16,6,12);
		OLED_ShowCHinese(32,6,weekday? weekday+12:7+12);
}

void UpdateTimeOnScreen_first() {
    static int old_second = -1, old_minute = -1, old_hour = -1, old_day = -1, old_month = -1, old_year = -1;
    static int old_weekday = -1;
	
	 
	  OLED_ShowString(104, 4, "  ");
	
    // 更新年份、月份、日期
    if (year != old_year || month != old_month || day != old_day) {
        OLED_ShowNum(0, 2, year, 4, 14);
        OLED_ShowNum(32+16,2,month,2,14);
        OLED_ShowNum(80,2,day,2,14);
        old_year = year;
        old_month = month;
        old_day = day;
    }

    // 更新星期
    if (weekday != old_weekday) {
        OLED_ShowCHinese(32,6,weekday? weekday+12:7+12);
        old_weekday = weekday;
    }

    // 更新小时、分钟、秒钟
    if (hour != old_hour) {
        OLED_ShowNum(0, 4, hour, 2, 14);
        old_hour = hour;
    }
    if (minute != old_minute) {
        OLED_ShowNum(32,4,minute,2,14);
        old_minute = minute;
    }
    if (second != old_second) {
        OLED_ShowNum(64,4,second,2,14);
        old_second = second;
    }
}

void UpdateTimeOnScreen_second() {
    static int old_second = -1, old_minute = -1, old_hour = -1, old_day = -1, old_month = -1, old_year = -1;
    static int old_weekday = -1;
	
    // 更新年份、月份、日期
    if (year != old_year || month != old_month || day != old_day) {
        OLED_ShowNum(0, 2, year, 4, 14);
        OLED_ShowNum(32+16,2,month,2,14);
        OLED_ShowNum(80,2,day,2,14);
        old_year = year;
        old_month = month;
        old_day = day;
    }

    // 更新星期
    if (weekday != old_weekday) {
        OLED_ShowCHinese(32,6,weekday? weekday+12:7+12);
        old_weekday = weekday;
    }
		
		 if(!ampm)
		 OLED_ShowString(112, 4, "AM");
		 else
		 OLED_ShowString(112, 4, "PM");

    // 更新小时、分钟、秒钟
    if (hour != old_hour) {
			
			if(ampm&&hour!=12)
			{
				OLED_ShowNum(0, 4, hour-12, 2, 14);
			}
			else
			OLED_ShowNum(0, 4, hour, 2, 14);
			
        old_hour = hour;
    }
    if (minute != old_minute) {
        OLED_ShowNum(32,4,minute,2,14);
        old_minute = minute;
    }
    if (second != old_second) {
        OLED_ShowNum(64,4,second,2,14);
        old_second = second;
    }
}




void renew(){ //to update the number on the screen
	  OLED_ShowCHinese(0,2,21);
		OLED_ShowCHinese(13,2,21);
		OLED_ShowNum(0, 2, cyear, 4, 14);
	
	  OLED_ShowCHinese(48,2,21);
		OLED_ShowNum(32+16,2,cmonth,2,14);
	
	  OLED_ShowCHinese(80,2,21);
		OLED_ShowNum(80,2,cday,2,14);
	
	  OLED_ShowCHinese(0,4,21);
	 if(mode==2)
		 OLED_ShowNum(0,4,chour,2,14);
	 else if(mode==4)
		 OLED_ShowNum(0,4,chour>12? chour-12:chour,2,14);
	 
	  OLED_ShowCHinese(32,4,21);
		OLED_ShowNum(32,4,cminute,2,14);
	
	  OLED_ShowCHinese(64,4,21);
		OLED_ShowNum(64,4,csecond,2,14);
}

void ChangeTime_first(){  //in mode2 to change the time
	
	renew();
	
	if(cursor==0)//year
	{

		if(mode_flag[2]==false)
		{
			OLED_ShowCHinese(0,2,20);
			OLED_ShowCHinese(13,2,20);
			mode_flag[2]=!mode_flag[2];
		}
		else
		{
			OLED_ShowCHinese(0,2,21);
			OLED_ShowCHinese(13,2,21);
			OLED_ShowNum(0, 2, cyear, 4, 14);
			mode_flag[2]=!mode_flag[2];
		}
	}
	else if(cursor==1)//month
	{

	  if(mode_flag[2]==false)
	  {
			OLED_ShowCHinese(48,2,20);
			mode_flag[2]=!mode_flag[2];
		}
		else
		{
			OLED_ShowCHinese(48,2,21);
			OLED_ShowNum(32+16,2,cmonth,2,14);
			mode_flag[2]=!mode_flag[2];
		}
	}
	else if(cursor==2)//day
	{
		
		if(mode_flag[2]==false)
	  {
			OLED_ShowCHinese(80,2,20);
			mode_flag[2]=!mode_flag[2];
		}
		else
		{
			OLED_ShowCHinese(80,2,21);
			OLED_ShowNum(80,2,cday,2,14);
			mode_flag[2]=!mode_flag[2];
		}
	}
	else if(cursor==3)//hour
	{
		
		if(mode_flag[2]==false)
	  {
			OLED_ShowCHinese(0,4,20);
			mode_flag[2]=!mode_flag[2];
		}
		else
		{
			OLED_ShowCHinese(0,4,21);
			OLED_ShowNum(0,4,chour,2,14);
			mode_flag[2]=!mode_flag[2];
		}
	}
	else if(cursor==4)//minute
	{
		
		if(mode_flag[2]==false)
	  {
			OLED_ShowCHinese(32,4,20);
			mode_flag[2]=!mode_flag[2];
		}
		else
		{
			OLED_ShowCHinese(32,4,21);
			OLED_ShowNum(32,4,cminute,2,14);
			mode_flag[2]=!mode_flag[2];
		}
	}
	else if(cursor==5)//second
	{
		
		if(mode_flag[2]==false)
	  {
			OLED_ShowCHinese(64,4,20);
			mode_flag[2]=!mode_flag[2];
		}
		else
		{
			OLED_ShowCHinese(64,4,21);
			OLED_ShowNum(64,4,csecond,2,14);
			mode_flag[2]=!mode_flag[2];
		}
		
	}

}




void ChangeTime_second(){ //in mode 4 yo change the time
	renew();
	OLED_ShowCHinese(112,4,21);
	OLED_ShowString(112,4, campm? "PM":"AM");
	if(cursor==0)//year
	{
		
		if(mode_flag[4]==false)
		{
			OLED_ShowCHinese(0,2,20);
			OLED_ShowCHinese(13,2,20);
			mode_flag[4]=!mode_flag[4];
		}
		else
		{
			OLED_ShowCHinese(0,2,21);
			OLED_ShowCHinese(13,2,21);
			OLED_ShowNum(0, 2, cyear, 4, 14);
			mode_flag[4]=!mode_flag[4];
		}
	}
	else if(cursor==1)//month
	{

	  if(mode_flag[4]==false)
	  {
			OLED_ShowCHinese(48,2,20);
			mode_flag[4]=!mode_flag[4];
		}
		else
		{
			OLED_ShowCHinese(48,2,21);
			OLED_ShowNum(32+16,2,cmonth,2,14);
			mode_flag[4]=!mode_flag[4];
		}
	}
	else if(cursor==2)//day
	{
		
		if(mode_flag[4]==false)
	  {
			OLED_ShowCHinese(80,2,20);
			mode_flag[4]=!mode_flag[4];
		}
		else
		{
			OLED_ShowCHinese(80,2,21);
			OLED_ShowNum(80,2,cday,2,14);
			mode_flag[4]=!mode_flag[4];
		}
	}
	else if(cursor==3)//hour
	{
		
		if(mode_flag[4]==false)
	  {
			OLED_ShowCHinese(0,4,20);
			mode_flag[4]=!mode_flag[4];
		}
		else
		{
			OLED_ShowCHinese(0,4,21);
			OLED_ShowNum(0,4,chour>12? chour-12:chour,2,14);
			mode_flag[4]=!mode_flag[4];
		}
	}
	else if(cursor==4)//minute
	{
		
		if(mode_flag[4]==false)
	  {
			OLED_ShowCHinese(32,4,20);
			mode_flag[4]=!mode_flag[4];
		}
		else
		{
			OLED_ShowCHinese(32,4,21);
			OLED_ShowNum(32,4,cminute,2,14);
			mode_flag[4]=!mode_flag[4];
		}
	}
	else if(cursor==5)//second
	{
		
		if(mode_flag[4]==false)
	  {
			OLED_ShowCHinese(64,4,20);
			mode_flag[4]=!mode_flag[4];
		}
		else
		{
			OLED_ShowCHinese(64,4,21);
			OLED_ShowNum(64,4,csecond,2,14);
			mode_flag[4]=!mode_flag[4];
		}
	}
	else if(cursor==6)//ampm
	{
		if(mode_flag[4]==false)
	  {
			OLED_ShowCHinese(112,4,20);
			mode_flag[4]=!mode_flag[4];
		}
		else
		{
			OLED_ShowCHinese(112,4,21);
			OLED_ShowString(112,4, campm? "PM":"AM");
			mode_flag[4]=!mode_flag[4];
		}
	}
}



void Alarmset(){
	  page=(int)(cursor/3)+1;
	  OLED_ShowCHinese(0,4,21);
	  OLED_ShowCHinese(32,4,21);
	  OLED_ShowCHinese(64,4,21);
	  OLED_ShowNum(0, 4, My_Alarm[page].hour, 2, 14);
	  OLED_ShowCHinese(16,4,8);
	  OLED_ShowNum(32,4,My_Alarm[page].mimute,2,14);
	  OLED_ShowCHinese(48,4,9);
	  OLED_ShowNum(64,4,My_Alarm[page].second,2,14);
	  OLED_ShowCHinese(80,4,10);
	
	  if(cursor%3+1==1)//hour
	  {
		
		  if(mode_flag[5]==false)
	    {
		  	OLED_ShowCHinese(0,4,20);
		  	mode_flag[5]=!mode_flag[5];
		  }
	  	else
	  	{
	   		OLED_ShowCHinese(0,4,21);
		   	OLED_ShowNum(0,4,My_Alarm[page].hour,2,14);
			  mode_flag[5]=!mode_flag[5];
	  	}
	  }
	  else if(cursor%3+1==2)//minute
	  {
		
	  	if(mode_flag[5]==false)
	    {
		  	OLED_ShowCHinese(32,4,20);
		  	mode_flag[5]=!mode_flag[5];
		  }
	  	else
	  	{
	  		OLED_ShowCHinese(32,4,21);
	  		OLED_ShowNum(32,4,My_Alarm[page].mimute,2,14);
	  		mode_flag[5]=!mode_flag[5];
	  	}
	  }
	  else if(cursor%3+1==3)//second
	  {
	 	
		  if(mode_flag[5]==false)
	    {
		  	OLED_ShowCHinese(64,4,20);
		  	mode_flag[5]=!mode_flag[5];
	  	}
		  else
		  {
		  	OLED_ShowCHinese(64,4,21);
		  	OLED_ShowNum(64,4,My_Alarm[page].second,2,14);
		  	mode_flag[5]=!mode_flag[5];
	  	}
		
	  }
	
}

bool CheckTime_first() {   //to satisfy the standard
	
	
    // 检查月份是否有效
    if (cmonth < 1 || cmonth > 12) {
        return false;
    }
    
    // 检查天是否有效
    if (cday < 1) {
        return false;
    }

    // 检查每个月的天数
    if (cmonth == 4 || cmonth == 6 || cmonth == 9 || cmonth == 11) {
        if (cday > 30) {
            return false;
        }
    } else if (cmonth == 2) {
        // 正确处理闰年
        if ((cyear % 4 == 0 && cyear % 100 != 0) || (cyear % 400 == 0)) {
            if (cday > 29) {
                return false;
            }
        } else {
            if (cday > 28) {
                return false;
            }
        }
    } else if (cday > 31) {
        return false;
    }

    return true;
}
bool CheckTime_second() {  //to satisfy the standard
	
	  if(campm==true)//pm
		{
			if(chour<=0||chour>12) return false;
			return true;
		}
		else//am
		{
			if(chour<0||chour>=12) return false;
			return true;
		}
    // 检查月份是否有效
    if (cmonth < 1 || cmonth > 12) {
        return false;
    }
    
    // 检查天是否有效
    if (cday < 1) {
        return false;
    }

    // 检查每个月的天数
    if (cmonth == 4 || cmonth == 6 || cmonth == 9 || cmonth == 11) {
        if (cday > 30) {
            return false;
        }
    } else if (cmonth == 2) {
        // 正确处理闰年
        if ((cyear % 4 == 0 && cyear % 100 != 0) || (cyear % 400 == 0)) {
            if (cday > 29) {
                return false;
            }
        } else {
            if (cday > 28) {
                return false;
            }
        }
    } else if (cday > 31) {
        return false;
    }

    return true;
}






bool CheckAlarm(){
	return (hour>=0&&hour<=23)&&(minute>=0&&minute<=59)&&(second>=0&&second<=59);
}

bool old=false;

void ShowAlarm(){
	OLED_ShowCHinese(0,0,22);
	OLED_ShowCHinese(16,0,23);
	OLED_ShowCHinese(32,0,13+(int)(cursor/3));
	if(old!=My_Alarm[page].on)
	{
		OLED_ShowCHinese(0,6,21);
		OLED_ShowCHinese(16,6,21);
		OLED_ShowCHinese(32,6,21);
		old=My_Alarm[page].on;
	}
	OLED_ShowString(2,6,My_Alarm[page].on? "ON":"OFF");
	
}


int thour=0,tminute=0,tsecond=0;
int old_thour=-1,old_tminute=-1,old_tsecond=-1;
bool tbegin=false;

void UpdateCount(){
	if(tbegin)
		tsecond++;
	if(tsecond==60)
	{
		tsecond=0;
		tminute++;
	}
	if(tminute==60)
	{
		tminute=0;
		thour++;
	}
	if(thour==100)
		thour=0;
	
	
	if(mode==6)
	{
		if(old_tsecond!=tsecond)
	  {
	  	OLED_ShowNum(64,4,tsecond,2,14);
	  	old_tsecond=tsecond;
	  }
  	if(old_tminute!=tminute)
   	{
		  OLED_ShowNum(32,4,tminute,2,14);
	  	old_tminute=tminute;
	  }
	  if(old_thour!=thour)
	  {
	  	OLED_ShowNum(0,4,thour,2,14);
	  	old_thour=thour;
	  }
	}
}
void Count(){
	if(mode_flag[6]==false)
	{
		OLED_Clear();
		mode_flag[6]=true;
	}
	OLED_ShowCHinese(0,0,28);
	OLED_ShowCHinese(16,0,29);
	OLED_ShowCHinese(32,0,30);
	

	OLED_ShowCHinese(16,4,8);

	OLED_ShowCHinese(48,4,9);

	OLED_ShowCHinese(80,4,10);
	
	OLED_ShowString(2,6,tbegin? "ON":"OFF");
	
	
}

int main(void){
    SYSCFG_DL_init();
    OLED_Init();
    OLED_Clear();
	
	
	  DL_TimerG_startCounter(TIMER_0_INST);//
		NVIC_EnableIRQ(TIMER_0_INST_INT_IRQN);
   
	
	//matkey
    NVIC_EnableIRQ(MAT_KEY_INT_IRQN); // IOÖÐ¶ÏÊ¹ÄÜ
    DL_GPIO_clearPins(MAT_KEY_PORT, MAT_KEY_ROW0_PIN | MAT_KEY_ROW1_PIN | MAT_KEY_ROW2_PIN | MAT_KEY_ROW3_PIN); // 0000

	  for(int i=0;i<=17;i++)
		 data[i]=*(int *)(ADDRESS+8*i);
	  has_save=data[18];
	
	
	
	  for(int i=1;i<=3;i++) 
	  {
			My_Alarm[i].hour=My_Alarm[i].mimute=My_Alarm[i].second=0;
			My_Alarm[i].on=false;
		}
		
		Reknow();
		
	
    OLED_Clear();
	  //ShowTime();
    while (1)
    {
			for(int i=1;i<=3;i++)
     	{
		  	if(My_Alarm[i].on)
	  		{
		  		if(My_Alarm[i].hour==hour&&My_Alarm[i].mimute==minute&&My_Alarm[i].second==second)
		  		{
		  			for(int i=1;i<=100;i++)
		  			{
			  			DL_GPIO_togglePins(Light_PORT,Light_LED0_PIN);
		    			DL_GPIO_togglePins(Light_PORT,Light_LED1_PIN);
			  			DL_GPIO_togglePins(Light_PORT,Light_LED2_PIN);
			  			DL_GPIO_togglePins(Light_PORT,Light_LED3_PIN);
			  			delay_ms(100);
			  		}
			  		DL_GPIO_setPins(Light_PORT,Light_LED0_PIN);
			  		DL_GPIO_setPins(Light_PORT,Light_LED1_PIN);
		  			DL_GPIO_setPins(Light_PORT,Light_LED2_PIN);
		  			DL_GPIO_setPins(Light_PORT,Light_LED3_PIN);
			  	} 
		  	}
		  }
				if(key_num!=0)
				{
					if(key_num==10)
					{
						if(mode==6)
						{
							tbegin=false;
							thour=tminute=tsecond=0;
							OLED_ShowNum(0,4,tsecond,2,14);
	            OLED_ShowNum(32,4,tminute,2,14);
	            OLED_ShowNum(64,4,tminute,2,14);
						}
					}
					if(key_num==11)//切换模式
					{
						mode++;
						cursor=1;
						if(mode==7)
							mode=1;
						for(int i=1;i<=6;i++)
						mode_flag[i]=false;
						cflag=false;
						calarm=false;
						if(mode>=1&&mode<=4)
						{
							OLED_Clear();
							ShowTime();
							if(mode==2)
								UpdateTimeOnScreen_first();
							if(mode==4)
								UpdateTimeOnScreen_second();
						}
						
					}
					if(key_num==12)//减法模式
					{
						if(mode==2)
						{
							switch(cursor){
								case 0:cyear--;break;
								case 1:cmonth--;break;
								case 2:cday--;break;
								case 3:chour--;break;
								case 4:cminute--;break;
								case 5:csecond--;break;
								default: break;
							}
							UpdateChange_first();
						}
						if(mode==4)
						{
							switch(cursor){
								case 0:cyear--;break;
								case 1:cmonth--;break;
								case 2:cday--;break;
								case 3:chour--;break;
								case 4:cminute--;break;
								case 5:csecond--;break;
								case 6:campm=!campm;break;
								default: break;
							}
							UpdateChange_second();
						}
						if(mode==5)
						{
							switch(cursor%3+1){
								case 1:My_Alarm[page].hour--;break;
								case 2:My_Alarm[page].mimute--;break;
								case 3:My_Alarm[page].second--;break;
								default: break;
							}
							UpdateChange_Alarm();
						}
					}
					if(key_num==13)//光标向左
					{
						cursor--;
						if(mode==2)
						{
							if(cursor<0)
							cursor+=6;
						}
						if(mode==4)
						{
							if(cursor<0)
							cursor+=7;
						}
						if(mode==5)
						{
							if(cursor<0)
								cursor+=9;
						}
					}
					if(key_num==14)//光标向右
					{
						cursor++;
						if(mode==2)
						{
							if(cursor>5)
							cursor-=6;
						}
						if(mode==4)
						{
							if(cursor>6)
							cursor-=7;
						}
						if(mode==5)
						{
							if(cursor>8)
							cursor-=9;
						}
					}
					
					if(key_num==15)//保存
					{
						if(mode==1||mode==3)
						{
							Save();
							has_save=true;
							OLED_ShowString(64,6,"OK");
							delay_ms(200);
							OLED_ShowString(64,6,"  ");
						}
						if(mode==2)
						{
							if(CheckTime_first())
							{
								year=cyear;
						   	month=cmonth;
						  	day=cday;
							  hour=chour;
						  	minute=cminute;
						  	second=csecond;
						  	ampm=campm;
						 		OLED_Clear();
								OLED_ShowString(0,0,"Save Comleted!");
								delay_ms(800);
								OLED_Clear();
								mode=1;
								ShowTime();
								cflag=false;
							}
							else
							{
								OLED_Clear();
								OLED_ShowString(0,0,"Wrong!Try Again!");
								delay_ms(800);
								OLED_Clear();
								ShowTime();
							}
						}
						if(mode==4)
						{
							if(CheckTime_second())
							{
								year=cyear;
						   	month=cmonth;
						  	day=cday;
							  if(campm==true&&chour!=12)
									hour=chour+12;
								else hour=chour;
						  	minute=cminute;
						  	second=csecond;
						  	ampm=campm;
						 		OLED_Clear();
								OLED_ShowString(0,0,"Save Comleted!");
								delay_ms(800);
								OLED_Clear();
								mode=3;
								ShowTime();
								cflag=false;
							}
							else
							{
								OLED_Clear();
								OLED_ShowString(0,0,"Wrong!Try Again!");
								delay_ms(800);
								OLED_Clear();
								ShowTime();
							}
						}
						if(mode==5)
						{
							if(CheckAlarm())
							{
								OLED_Clear();
								My_Alarm[page].on=!My_Alarm[page].on;
								OLED_ShowString(0,0,"Save Comleted!");
								delay_ms(100);
								OLED_ShowString(0,0,"                ");
								mode=5;
							}
							else
							{
								OLED_Clear();
								OLED_ShowString(0,0,"Wrong!Try Again!");
								delay_ms(800);
								OLED_Clear();
								ShowAlarm();//展示是第几个闹钟
			          Alarmset();
							}
						}
						if(mode==6)
						{
							tbegin=!tbegin;
							OLED_ShowString(2,6,"   ");
							Count();
						}
					}
					if(key_num==16)//加法模式
					{
						if(mode==2)
						{
							switch(cursor){
								case 0:cyear++;break;
								case 1:cmonth++;break;
								case 2:cday++;break;
								case 3:chour++;break;
								case 4:cminute++;break;
								case 5:csecond++;break;
								default: break;
							}
							UpdateChange_first();
						}
						if(mode==4)
						{
							switch(cursor){
								case 0:cyear++;break;
								case 1:cmonth++;break;
								case 2:cday++;break;
								case 3:chour++;break;
								case 4:cminute++;break;
								case 5:csecond++;break;
								case 6:campm=!campm;break;
								default: break;
							}
							UpdateChange_second();
						}
						if(mode==5)
						{
							switch(cursor%3+1){
								case 1:My_Alarm[page].hour++;break;
								case 2:My_Alarm[page].mimute++;break;
								case 3:My_Alarm[page].second++;break;
								default: break;
							}
							UpdateChange_Alarm();
						}
					}
					key_num=0;
				}
    }
}


void TIMER_0_INST_IRQHandler (void){
	
		DL_GPIO_togglePins(OLED_PORT, OLED_LED_PIN);
    UpdateTime();
	  
	if(tbegin)
	{
		UpdateCount();
	}
	
	  
	  //OLED_Clear();
	  //ShowTime();
	if(cflag==false)
	{
		cyear=year;
	  cmonth=month;
	  cday=day;
	  chour=hour;
	  cminute=minute;
	  csecond=second;
		campm=ampm;
	}
	  
	OLED_ShowNum(112,6,mode,2,14);
	  if(mode==1)//24h time show
	  {
			cflag=false;
			if(mode_flag[1]==false)
			{
				ShowTime();
				mode_flag[1]=true;
			}
			UpdateTimeOnScreen_first();
		}
		else if(mode==2)//24h time set
		{
			if(!cflag)
			{
				UpdateTimeOnScreen_first();
				cflag=true;
			}
			ChangeTime_first();
		}
		else if(mode==3)//12h time show
		{
			cflag=false;
			if(mode_flag[3]==false)
			{
				ShowTime();
				mode_flag[3]=true;
			}
			UpdateTimeOnScreen_second();
		}
		else if(mode==4)//12h time set
		{
			if(!cflag)
			{
				UpdateTimeOnScreen_second();
				cflag=true;
			}
			ChangeTime_second();
			
		}
		else if(mode==5)//alarm set
		{
			cflag=false;
			if(!calarm)
			{
				OLED_Clear();
				calarm=true;
			}
			ShowAlarm();//展示是第几个闹钟
			Alarmset();
		}
		else if(mode==6)
		{
			cflag=false;
			Count();
			if(!tbegin)
			{
				OLED_ShowNum(64,4,tsecond,2,14);
	      OLED_ShowNum(32,4,tminute,2,14);
	      OLED_ShowNum(0,4,thour,2,14);
			}
		}
	  
			
		
}



void GROUP1_IRQHandler(void){
  uint32_t col_pin = 0;

  int8_t col = -1;
  int8_t row = -1;
	
	//OLED_ShowNum(0,0,114514,8,14);
  switch (DL_GPIO_getPendingInterrupt(MAT_KEY_PORT)) // »ñÈ¡col
  {
		
  case MAT_KEY_COL0_IIDX:
    col = 0;
    col_pin = MAT_KEY_COL0_PIN;
    break;
  case MAT_KEY_COL1_IIDX:
    col = 1;
    col_pin = MAT_KEY_COL1_PIN;
    break;
  case MAT_KEY_COL2_IIDX:
    col = 2;
    col_pin = MAT_KEY_COL2_PIN;
    break;
  case MAT_KEY_COL3_IIDX:
    col = 3;
    col_pin = MAT_KEY_COL3_PIN;
    break;
  default:
    break;
  }
  if (col != -1)
  {
    delay_ms(10);                                   // °´¼üÏû¶¶
    if (!(DL_GPIO_readPins(MAT_KEY_PORT, col_pin))) // °´ÏÂ¶ÔÓ¦ÁÐ
    {
      DL_GPIO_setPins(MAT_KEY_PORT, MAT_KEY_ROW2_PIN | MAT_KEY_ROW3_PIN); // 0000->0011
      delay_ms(10);
      if (!(DL_GPIO_readPins(MAT_KEY_PORT, col_pin))) // rowÎª0»ò1
      {
        DL_GPIO_setPins(MAT_KEY_PORT, MAT_KEY_ROW1_PIN); // 0011->0111
        delay_ms(10);
        if (!(DL_GPIO_readPins(MAT_KEY_PORT, col_pin))) // rowÎª0
        {
          row = 0;
        }
        else // rowÎª1
        {
          row = 1;
        }
      }
      else // rowÎª2»ò3
      {
        DL_GPIO_clearPins(MAT_KEY_PORT, MAT_KEY_ROW2_PIN); // 0011->1101
        DL_GPIO_setPins(MAT_KEY_PORT, MAT_KEY_ROW0_PIN | MAT_KEY_ROW1_PIN);
        delay_ms(10);
        if (!(DL_GPIO_readPins(MAT_KEY_PORT, col_pin))) // rowÎª2
        {
          row = 2;
        }
        else // rowÎª3
        {
          row = 3;
        }
      }

      DL_GPIO_clearPins(MAT_KEY_PORT, MAT_KEY_ROW0_PIN | MAT_KEY_ROW1_PIN | MAT_KEY_ROW2_PIN | MAT_KEY_ROW3_PIN); // 0000
      delay_ms(10);                                                                                               // ·ÀÖ¹ÖØÖÃÐÐÊä³öºóÔÙ´Î½øÈëÖÐ¶Ï
      key_num = row * 4 + col + 1;
      DL_GPIO_clearInterruptStatus(MAT_KEY_PORT, MAT_KEY_COL0_PIN | MAT_KEY_COL1_PIN | MAT_KEY_COL2_PIN | MAT_KEY_COL3_PIN); // Çå³ý°´¼ü¶¶¶¯»òÕß¶þ·ÖÉ¨ÃèÊ±²úÉúµÄÖÐ¶ÏÇëÇó
    }
  }
	
	//OLED_ShowString(0,0,"Wish you a Happy New Year!");
}



