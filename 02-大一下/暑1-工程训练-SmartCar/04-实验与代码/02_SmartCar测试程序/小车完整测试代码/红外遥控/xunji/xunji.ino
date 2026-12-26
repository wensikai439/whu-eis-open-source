#include "IRremote.h"   //红外解码库
#include "Adafruit_NeoPixel.h"  //彩色灯珠驱动
#include "comm.h"   //传感器数据读取
#include "motor.h"  //电机控制

#define PIN            4
#define NUMPIXELS      2
Adafruit_NeoPixel pixels = Adafruit_NeoPixel(NUMPIXELS, PIN, NEO_GRB + NEO_KHZ800); 

int   RECV_PIN = 19;//红外引脚A5
int   motorR = 100;
int   motorL = 100;
int   motor_flag = 0;
long int b=0;

IRrecv irrecv(RECV_PIN);
decode_results results;

void setup() 
{
    shift_reg_init(); //传感器初始化
    motor_init();     //电机初始化
    pixels.begin();   //彩色LED初始化
    irrecv.enableIRIn(); //初始化红外遥控
    Serial.begin(9600); //配置串口
}


void loop() {
      reload_shift_reg();//刷新寄存器
      if (irrecv.decode(&results)) //接收到数据
      {
       Serial.println(results.value,HEX);//串口调试
       if( results.value==0XFFA25D)//CH- 
          motor_flag = 1;
        else if(results.value==0XFF629D)//CH
        motor_flag = 0;
          b = results.value;
          if( motor_flag ==1)
          {
              switch (b)
              {
                 case 0XFFA25D: //CH- 
                    if(motorL<0&&motorR<0)
                    motor_step(-motorL,-motorR); //前进
                    else
                    motor_step(motorL,motorR);
                    break;  //前进
                    
                 case 0XFFC23D: // 第二排第三个
                    if(motorL<0&&motorR<0)
                    motor_step(motorL,motorR);  //后退
                    else
                    motor_step(-motorL,-motorR);
                    break;  //后退
                    
                 case 0XFF02FD:motor_step(60,110);delay(50);break; //左转 第二排中间一个
                 case 0XFF22DD:motor_step(110,60);delay(50);break; //右转 第二排第一个
                 case 0XFF629D:motor_step(0,0);motorL = 100;motorR = 100;break;  //停车 CH
                  
                 case 0XFFE01F: //-
                    motorR -= 10;   //减速
                    motorL -= 10;
                    motor_step(motorL,motorR);
                    break;

                 case 0XFFA857://+
                      motorR += 10;   //加速
                      motorL += 10;
                      motor_step(motorL,motorR);
                      break;
              }
          }
          if( motor_flag ==0)
          motor_step(0,0);
        irrecv.resume(); // 接收下一个数据
      }

}
