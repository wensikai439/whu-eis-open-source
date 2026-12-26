#include "Adafruit_NeoPixel.h"  //彩色灯珠驱动
#include "comm.h"               //传感器数据读取
#include "motor.h"              //电机控制
extern unsigned int a;
#define PIN            4
#define NUMPIXELS      2
Adafruit_NeoPixel pixels = Adafruit_NeoPixel(NUMPIXELS, PIN, NEO_GRB + NEO_KHZ800);

void setup() 
{
    Serial.begin(9600); 
    shift_reg_init();   //传感器初始化
    motor_init();       //电机初始化
    pixels.begin();     //彩色灯珠初始化
}

void hit_fun()//防撞防掉落
{
    motor_step(100,100);

    if (sensor.switcher_front_left_2 == 1)
    {
        motor_step(-100,-100,1,1);
        motor_step(100,-100,2,2);
    }
    if (sensor.switcher_front_left_1 == 1)
    {
        motor_step(-100,-100,1,1);
        motor_step(100,-100,1,1);
    }
    if (sensor.switcher_front_right_1 == 1)
    {
        motor_step(-100,-100,1,1);
        motor_step(-100,100,1,1);
    }
    if (sensor.switcher_front_right_2 == 1)
    {
        motor_step(-100,-100,1,1);
        motor_step(-100,100,2,2);
    }

    static char cnt1=0,cnt2=0,cnt3=0,cnt4=0;
    if(sensor.ir_left_3 == 1 || sensor.ir_left_2 == 1)
    {
        cnt1++;
        if(cnt1 >= 5)
        {
            motor_step(-100,-100,1,1);
            motor_step(100,-100,2,2);
        }
    }
    else
        cnt1 = 0;
    if (sensor.ir_left_1 == 1)
    {
        cnt2++;
        if(cnt2 >= 5)
        {
            motor_step(-100,-100,1,1);
            motor_step(100,-100,1,1);
        }
    }
    else
        cnt2 = 0;
    if(sensor.ir_right_1 == 1 || sensor.ir_mid == 1)
    {
        cnt3++;
        if(cnt3 >= 5)
        {
            motor_step(-100,-100,1,1);
            motor_step(-100,100,1,1);
        }
    }
    else
        cnt3 = 0;
    if(/*sensor.ir_right_2 == 1||*/  sensor.ir_right_3 == 1)
    {
        cnt4++;
        if(cnt4 >= 5)
        {
            motor_step(-100,-100,1,1);
            motor_step(-100,100,2,2);
        }
    }
    else
        cnt4 = 0;
}
void loop()                                                                             
{   
  reload_shift_reg();
  hit_fun();
}
