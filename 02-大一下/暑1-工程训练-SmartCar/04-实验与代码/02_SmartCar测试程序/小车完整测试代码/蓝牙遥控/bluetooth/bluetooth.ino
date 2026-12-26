#include "Adafruit_NeoPixel.h"  //彩色灯珠驱动
#include "comm.h"               //传感器数据读取
#include "motor.h"              //电机控制

#define PIN            4
#define NUMPIXELS      2
Adafruit_NeoPixel pixels = Adafruit_NeoPixel(NUMPIXELS, PIN, NEO_GRB + NEO_KHZ800);
int inChar;   //串口读取数据变量
int motorR = 100,motorL = 100;
void setup() 
{
    shift_reg_init();   //传感器初始化
    motor_init();       //电机初始化
    pixels.begin();     //彩色灯珠初始化
    Serial.begin(9600); //配置串口
}

void loop()                                                                             
{
   while (Serial.available() > 0) //判断串口有没有数据 
   {
     inChar = Serial.read();      // 从串口读取数据
//     Serial.println(inChar,HEX);  //串口调试
     switch(inChar)
     {
        case 0xaa:
          if(motorL<0&&motorR<0)
          motor_step(-motorL,-motorR); //前进
          else
          motor_step(motorL,motorR);/*Serial.print("前进")*/;
          break;  //前进
          
        case 0xBB:motor_step(0,0);motorL = 100;motorR = 100;break;      //停车
        case 0xcc:motor_step(60,110);delay(50);break; //左转
        case 0xdd:motor_step(110,60);delay(50);break; //右转
        
        case 0xee:
          if(motorL<0&&motorR<0)
          motor_step(motorL,motorR);  //后退
          else
          motor_step(-motorL,-motorR);
          break;  //后退
          
        case 0x10:
          motorR = motorR + 10;   //加速
          motorL = motorL + 10;
          motor_step(motorL,motorR);
          break;
          
       case 0x20:
          motorR = motorR - 10;   //减速
          motorL = motorL - 10;
          motor_step(motorL,motorR);
          Serial.println(motorL);
          break;
     }
    inChar = 0; 
   }
}
