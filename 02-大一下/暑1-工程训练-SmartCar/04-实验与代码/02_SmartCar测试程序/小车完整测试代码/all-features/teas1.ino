#include "Adafruit_NeoPixel.h"  //彩色灯珠驱动
#include "comm.h"   //传感器数据读取
#include "motor.h"  //电机控制

static int breath = 0; 
int key_flag,motor_flag,a6,a7;

//定义彩色LED
#define PIN            4  //引脚4
#define NUMPIXELS      2  //两个灯珠
Adafruit_NeoPixel pixels = Adafruit_NeoPixel(NUMPIXELS, PIN, NEO_GRB + NEO_KHZ800);
float Kp = 20, Ki = 0.01, Kd = 20;  //PID算法参数
float error = 0, P = 0, I = 0, D = 0;
float previous_error = 0, previous_I = 0;
int left_motor_speed = 0;
int right_motor_speed = 0;
int  PID_value = 0;
void setup() //初始化函数
{
    shift_reg_init(); //传感器初始化
    motor_init();     //电机初始化
    pixels.begin();   //彩色LED初始化

    Serial.begin(115200); //配置串口
}

void RGB_test() //RGB灯珠测试
{
    pixels.setPixelColor(0, pixels.Color(100,0,0)); //设定第一个灯珠颜色RGB(0~255) 绿色     pixels.setPixelColor(pin,vale) pin选择灯珠 0左边灯珠 1右边灯珠，vale选择颜色参数。
    pixels.setPixelColor(1, pixels.Color(100,0,0)); //设定第二个灯珠颜色                  pixels.Color(1,2,3) 1绿色  2红色  3蓝色 取值范围(0~255) 三原光原理
    pixels.show();  //显示设定好的颜色
    delay(1000);    //延迟1秒
    pixels.setPixelColor(0, pixels.Color(0,100,0));       //红色  
    pixels.setPixelColor(1, pixels.Color(0,100,0));
    pixels.show();
    delay(1000);
    pixels.setPixelColor(0, pixels.Color(0,0,100));       //蓝色 
    pixels.setPixelColor(1, pixels.Color(0,0,100));
    pixels.show();
    delay(1000);
  }

 void key_test()//按键测试
{   
    
    reload_shift_reg(); //刷新传感器数据
    if(sensor.key_1)    //按键1被按下//在comm.h内查表
    {
        pixels.setPixelColor(0, pixels.Color(100,0,0)); //设定第一个灯珠颜色RGB(0~255) 
        pixels.setPixelColor(1, pixels.Color(100,0,0)); //设定第二个灯珠颜色
        pixels.show();  //显示设定好的颜色
    }
    if(sensor.key_2)    //按键2被按下
    {
        pixels.setPixelColor(0, pixels.Color(0,150,0));
        pixels.setPixelColor(1, pixels.Color(0,150,0));
        pixels.show();
    } 
  }

  void Impact_switch_test()//碰撞开关测试
  {
       char r0,r1,g0,g1,b0,b1;
      reload_shift_reg(); //刷新传感器数据(必须)
      if(sensor.switcher_back_left) r0 = 100; else r0 = 0;        // 后左一碰撞开关  绿色
      if(sensor.switcher_front_left_2) g0 = 100; else g0 = 0;     // 前左二碰撞开关  红色  
      if(sensor.switcher_front_left_1) b0 = 100; else b0 = 0;     // 前左一碰撞开关  蓝色
      if(sensor.switcher_front_right_1) b1 = 100; else b1 = 0;    // 前右一碰撞开关  蓝色
      if(sensor.switcher_front_right_2) g1 = 100; else g1 = 0;    // 前右二碰撞开关  红色
      if(sensor.switcher_back_right) r1 = 100; else r1 = 0;       // 后右一碰撞开关  绿色
          
      pixels.setPixelColor(0, pixels.Color(r0,g0,b0)); //设定第一个灯珠颜色RGB(0~255)
      pixels.setPixelColor(1, pixels.Color(r1,g1,b1)); //设定第二个灯珠颜色
      pixels.show();  //显示设定好的颜色
   }
  
int read_ir_values() //计算小车偏移量
{
    if((sensor.ir_mid==0)&&(sensor.ir_left_1==0)&&(sensor.ir_left_2==0)&&(sensor.ir_left_3==0)&&(sensor.ir_right_1==0)&&(sensor.ir_right_2==0)&&(sensor.ir_right_3==0))
//        error=10
;               //停车
    else if(sensor.ir_left_2==1)     //左2压线
        error=3;
     else if(sensor.ir_left_1==1&&sensor.ir_left_2==1)//左12压线
        error=2;             
     else if(sensor.ir_left_2==1&&sensor.ir_left_3==1)//左23压线
        error=3.5;   
    else if(sensor.ir_left_3==1)      //左3压线
        error=4;
     else if(sensor.ir_right_2==1)  //右2压线 
        error=-3;
     else if (sensor.ir_right_3==1)   //右3压线
        error=-4;
     else if(sensor.ir_right_1==1&&sensor.ir_right_2==1)//右12压线
        error=-2;
     else if(sensor.ir_right_2==1&&sensor.ir_right_3==1)//右23压线
        error=-3.5;
     else if(((sensor.ir_mid==1)&&(sensor.ir_left_1==1))||((sensor.ir_mid==1)&&(sensor.ir_right_1==1))) //直行
         error=0;
     return error;
  }

  void calculate_pid()//PID算法
{
  P = error;
  I = I + error;
  D = error - previous_error;

  PID_value = (Kp * P) + (Ki * I) + (Kd * D);
  PID_value = constrain(PID_value, -100, 100);

  previous_error = error;
}

void motor_control()//设置电机速度
{
//   motor_step(100,100);
//   while(PID_value>1||PID_value<-1)
//   {
//     for(;PID_value>1;PID_value--)
//     {
      left_motor_speed = 100 - PID_value;
      right_motor_speed = 100 + PID_value;
//      motor_step(left_motor_speed, right_motor_speed);
//     }
//     for(;PID_value<-4;PID_value--)
//     {
//      left_motor_speed = 100 - 5;
//      right_motor_speed = 100 + 5;
//      motor_step(left_motor_speed, right_motor_speed);
//     }
//   } 
  motor_step(left_motor_speed, right_motor_speed);
}

  void motor_test()//电机测试
  {
      static int motor_right;
      static int motor_left;
      reload_shift_reg(); //刷新传感器数据(必须)
      if(sensor.key_1)
      {
          delay(100);
          if(sensor.key_1) //reload_shift_reg(); //消抖
          delay(20);
          if(motor_right == 0)
              motor_right = 150;    //前进  
          else if(motor_right == 150)
              motor_right = -150;   //后退
          else if(motor_right == -150)
              motor_right = 0;      //停车
      }
      if(sensor.key_2)
      {
          while(sensor.key_2) reload_shift_reg(); //消抖
          delay(20);
          if(motor_left == 0)
              motor_left = 150;
          else if(motor_left == 150)
              motor_left = -150;
          else if(motor_left == -150)
              motor_left = 0;
      }
      motor_set_PWM(motor_left,motor_right); //设定电机速度(左,右)(0~255)
    }
    
  void ir()//红外对管测试
  {
     char r0,r1,g0,g1,b0,b1;
    reload_shift_reg(); //刷新传感器数据
    if(sensor.ir_left_3) //左侧第三个(最外面)红外传感器测到黑线或悬空
        g0 = 100; //设定第1个灯珠亮红色
    else
        g0 = 0;
    if(sensor.ir_left_2) r0 = 100; else r0 = 0; //g红色  r绿色  b蓝色
    if(sensor.ir_left_1) b0 = 100; else b0 = 0;
    if(sensor.ir_right_1) b1 = 100; else b1 = 0;
    if(sensor.ir_right_2) r1 = 100; else r1 = 0;
    if(sensor.ir_right_3) g1 = 100; else g1 = 0;
    if(sensor.ir_mid) r0=r1=g0=g1=b0=b1 = 100;
        
    pixels.setPixelColor(0, pixels.Color(r0,g0,b0)); //设定第一个灯珠颜色RGB(0~255)
    pixels.setPixelColor(1, pixels.Color(r1,g1,b1)); //设定第二个灯珠颜色
    pixels.show();  //显示设定好的颜色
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
    if(sensor.ir_right_2 == 1 || sensor.ir_right_3 == 1)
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

void speed_test()//测速传感器测试
{
    static int state = 1;
    static int state_now = 0;
    reload_shift_reg();     //刷新传感器数据(必须)
//  Serial.print(a);
    if(left_pulse%2) 
    {   //显示测速状态
        pixels.setPixelColor(0, pixels.Color(0,0,100));
        pixels.show();
    }
    else
    {
        pixels.setPixelColor(0, pixels.Color(0,100,0));
        pixels.show();
    }
    
    if(right_pulse%2)
    {
        pixels.setPixelColor(1, pixels.Color(0,0,100));
        pixels.show();
    }
    else
    {
        pixels.setPixelColor(1, pixels.Color(0,100,0));
        pixels.show();
    }
    
    if(sensor.switcher_back_right)  //车体以左轮为圆心旋转360度
    {
        motor_step(0,150,0,48);//左转48个刻度
        motor_step(0,0);       //停止
    }

    if(sensor.switcher_back_left)   //车体以右轮为圆心旋转360度
    {
        motor_step(150,0,48,0);//右转48个刻度
        motor_step(0,0);       //停止
    }
  }
  
///////////////////////////////////////tianshu//////////////////////////////////
#define NORMAL          0
#define TURN_LEFT       1
#define GO_STRAIGHT     2
#define TURN_RIGHT      3
#define TURN_AROUND     4
#define STOP            5
u8 point = 0;     //当前点
char cross[60];   //左转1，直行2，右转3
char state_now = NORMAL;  //当前行驶状态

void trackline() //测试程序
{
    if(sensor.ir_mid && !sensor.ir_right_1 && !sensor.ir_left_1)
        motor_step(100,100);
    else if(sensor.ir_mid && sensor.ir_left_1)
        motor_step(80,120);
    else if(sensor.ir_mid && sensor.ir_right_1)
        motor_step(120,80);
    else if(sensor.ir_left_1)
        motor_step(50,130);
    else if(sensor.ir_right_1)
        motor_step(130,50);
}


///////////////////////////////////////tianshu//////////////////////////////////


int state = -1;  //0 stop 1 track 2 hit -1 test
int current_state = 0;

void LED_show()   //RGB呼吸灯
{
  static unsigned long t = millis();
  
  static char flag = 1;
  if (millis() - t < 20)
    return;
  t = millis();
  if (current_state == 0)
  {
    if (state == 2)
    {
      pixels.setPixelColor(0, pixels.Color(breath,breath/2,0)); //橙
      pixels.setPixelColor(1, pixels.Color(breath,breath/2,0));      
    }
    else if(state == 1)
    {                                    //绿  红    蓝
      pixels.setPixelColor(0, pixels.Color(0,breath,0));  //红
      pixels.setPixelColor(1, pixels.Color(0,breath,0));   
    }
    else if(state == 3)
    {
      pixels.setPixelColor(0, pixels.Color(breath,breath,0)); //黄
      pixels.setPixelColor(1, pixels.Color(breath,breath,0));   
    }
    else if(state == 4)
    {
      pixels.setPixelColor(0, pixels.Color(breath,0,0));   //绿
      pixels.setPixelColor(1, pixels.Color(breath,0,0));   
    }
     else if(state == 5)
    {
      pixels.setPixelColor(0, pixels.Color(breath,0,breath/2));   //蓝
      pixels.setPixelColor(1, pixels.Color(breath,0,breath/2));   
    }
      else if(state == 6)
    {
      pixels.setPixelColor(0, pixels.Color(0,breath,breath/2));   //紫
      pixels.setPixelColor(1, pixels.Color(0,breath,breath/2));   
    }
     else if(state == 7)
    {
      pixels.setPixelColor(0, pixels.Color(breath,breath,breath));   //白
      pixels.setPixelColor(1, pixels.Color(breath,breath,breath));   
    }
     else if(state == 8)
    {
      pixels.setPixelColor(0, pixels.Color(breath/2,breath,breath/2));   //粉
      pixels.setPixelColor(1, pixels.Color(breath/2,breath,breath/2));   
    }
    else if (state == -1)
    {
          pixels.setPixelColor(0, pixels.Color(25,25,150));         //这个颜色不好形容。。。。。。自己看灯珠。。
          pixels.setPixelColor(1, pixels.Color(25,25,150));

    }
  }
  else if (current_state == 1)
  {
    pixels.setPixelColor(0, pixels.Color(0,100,0));
    pixels.setPixelColor(1, pixels.Color(0,100,0));
  }
  else if (current_state == 2)
  {
    pixels.setPixelColor(0, pixels.Color(100,50,0));
    pixels.setPixelColor(1, pixels.Color(100,50,0));
  }
  else if (current_state == 3)
  {
//    pixels.setPixelColor(0, pixels.Color(0,50,50));
//    pixels.setPixelColor(1, pixels.Color(0,50,50));
  }
  else if (current_state == 4)
  {
//    pixels.setPixelColor(0, pixels.Color(0,100,100));
//    pixels.setPixelColor(1, pixels.Color(0,100,100));
  }

  breath = breath +  flag;
  
  if (breath >= 100)
  {       
    flag = -1;
    breath = 100;
  }
  if (breath <= 0)
  {
    flag = 1;
    breath = 0;
  }
  pixels.show(); // This sends the updated pixel 
}

void flash(int r, int g, int b)  //RGB灯珠闪烁
{
    pixels.setPixelColor(0, pixels.Color(r,g,b));
    pixels.setPixelColor(1, pixels.Color(r,g,b));
    pixels.show();
    delay(200);
    pixels.setPixelColor(0, pixels.Color(0,0,0));
    pixels.setPixelColor(1, pixels.Color(0,0,0));
    pixels.show();
    delay(200);
    pixels.setPixelColor(0, pixels.Color(r,g,b));
    pixels.setPixelColor(1, pixels.Color(r,g,b));
    pixels.show();
    delay(200);
    pixels.setPixelColor(0, pixels.Color(0,0,0));
    pixels.setPixelColor(1, pixels.Color(0,0,0));
    pixels.show();
    delay(200);
    pixels.setPixelColor(0, pixels.Color(r,g,b));
    pixels.setPixelColor(1, pixels.Color(r,g,b));
    pixels.show();
    delay(200);
    pixels.setPixelColor(0, pixels.Color(0,0,0));
    pixels.setPixelColor(1, pixels.Color(0,0,0));
    pixels.show();
    delay(200);
}

void loop()
{  
    reload_shift_reg();//寄存器刷新
    Serial.println(sensor.ir_right_3);  
    if (sensor.key_2)
    {
        unsigned long t = millis();
        delay(50);  //按下消抖
        if(sensor.key_2)
        {
            while(sensor.key_2 && millis() - t < 1000)  
              reload_shift_reg();
            if (millis() - t >= 1000) //判断长按
            {
//                if (state != -1)
//                    state = -1;
//                else
//                    state = 2;
            }
            else
            {   if(state ==-1)
                    state=1;        //RGB灯珠测试   
                else if (state == 1)
                    state = 2;      //按键测试 
                else if(state == 2)
                    state = 3;      //碰撞开关测试 
                else if(state == 3)
                    state = 4;      //红外对管测试
                else if(state == 4)
                    state = 5;      //电机测试
                else if(state == 5)
                    state = 6;      //测速传感器测试
                else if(state == 6)
                    state = 7;      //防撞防掉落
                else if(state == 7)
                 {
                    state = 8;      //寻线
                    motor_set_PWM(0,0);
                 }
                else if(state == 8)
                {
                    state = 1;
                    motor_set_PWM(0,0);
                }
            }
            delay(50);//弹起消抖
        }
    }
    
    if (sensor.key_1)
    {
        if (current_state == 0 && state != -1)
        {
            current_state = state;
             if (state == 1)
            {
                flash(0,100,0);
            }
            if (state == 2)
            {
                flash(100,50,0);
            }
            else if (state == 1)
            {
                flash(0,0,100);
            }
            else if (state == 3)
            {
                flash(100,100,0);
            }
            else if (state == 4)
            {
                flash(100,0,0);
            }
            else if (state == 5)
            {
                flash(100,0,50);
            }
            else if(state == 6)
            {
                flash(0,100,50);
            }
            else if(state == 7)
            {
                flash(100,100,100);
            }
             else if(state == 8)
            {
                flash(50,100,50);
            }
        }
        else
        {
            if (state == 2)
            {
              flash(100,50,0);
            }
            else if (state == 1)
            {
              flash(0,100,0);
            }
            else if (state == 3)
            {
              flash(100,100,0);
            }
            else if (state == 4)
            {
              flash(100,0,0);
            }
             else if (state == 5)
            {
                flash(100,0,50);
            }
            else if(state == 6)
            {
                flash(0,100,50);
            }
            else if(state == 7)
            {
                flash(100,100,100);
            }
              else if(state == 8)
            {
                flash(50,100,50);
            }
            current_state = 0;
        } 
    }
    
    switch (current_state)
    {
      case 1:
        RGB_test(); //RGB灯珠测试     
        break;
        
      case 2:
        while(1)
        {
          key_test();//按键测试  
          if(sensor.key_1)  //长按退出按键测试    
          {
              unsigned long t = millis();
              while(sensor.key_1 && millis() - t < 1000)  
              reload_shift_reg();
              if (millis() - t >= 1000) //判断长按
              {
                 key_flag = 1;    //长按标志位     
              }
          }
          if(key_flag==1)
          break;          //退出按键检测
        }
        break;
        
      case 3:
         Impact_switch_test();//碰撞开关测试              
        break;
        
      case 4:
        ir();               //红外对管测试                 
        break;
        
      case 5:
        while(1)
        {
          motor_test();//电机测试  
          if(sensor.key_1) //长按退出电机测试
          {
              unsigned long t = millis();
              while(sensor.key_1 && millis() - t < 1000)  
                reload_shift_reg();
                if (millis() - t >= 1000) //判断长按
                {
                    motor_flag = 1;       //长按标志位
                }
          }
          if(motor_flag==1)
          {
              motor_set_PWM(0,0); //退出电机测试 电机停止停车  设定电机速度(左,右)(0~255)
               break;             //退出电机测试
          }
        }
        break;
        
      case 6:
        speed_test();//测速传感器测试
        break; 

       case 7:  
          reload_shift_reg();//寄存器刷新
          hit_fun();         //防撞防掉落   
         break;

       case 8:
          reload_shift_reg();//寄存器刷新
          read_ir_values(); //刷新转弯角度
          calculate_pid();  //PID计算
          motor_control();  //电机控制
       break;
    }
    LED_show();//
}
