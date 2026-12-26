//c51编程学习

//CH5 中断
//中断编程需要EXi = 1，EA1=1，例如，允许定时器中断0的代码为：
    ET0  = 1;                   /* 先开T0中断 */
    EA   = 1;  
//允许外部中断0的代码为：
    EX0 = 1;
    EA = 1;
//这些位为IE寄存器的一些位。
//允许串口终端的代码为：
    ES = 1;
    EA  =1;
//中断配置还需要配置中断优先级，1为高优先级，0为低优先级
//配置方式：PT2,PT1,PT0,PX1,PX0,PS
//TCON   寄存器，地址88H，可位寻址，主要配置外部中断的触发方式。
//0为低电平触发，1为下降沿触发。IT0，IT1，例如配置外部中断0为低电平触发的语句为
IT0 = 0;
EX0 = 1;
EA = 1;
//配置定时器中断的方式则为（以定时器0，方式1为例）
TMOD &= 0xF0;//清除T0 配置
TMOD |=0x01;// 0000 0001,配置T0为方式1
TH0 = 0x3C;
TL0 = 0xB0; 

ET0 = 1;
EA = 1;

TR0 = 1; //启动定时器0
//串口中断的配置方式为：
/*
0：外部中断0

1：定时器0

2：外部中断1

3：定时器1

4：串口中断
*/

//定时器0中断程序举例：
void T0_ISR(void) interrupt 1{
    TH0 = 0x3C;
    TL0 = 0xB0;//装入定时器初值
    //中断处理程序
}
//外部中断0终端服务程序举例
void EX0_ISR(void) interrupt 0{
    //
}

//中断服务程序C51语法
//CH6 定时器
//与定时器相关的寄存器 
/*
TMOD 工作方式寄存器，地址89H不可寻址：
    GATE 门控
    C/T 模式选择，0为定时数内部时钟，1为数外部引脚脉冲。
    M1，M0为方式选择
    00：13位定时器
    01：16位定时器
    10：8位自动重装（常常用于串口）
    11：T0拆成2个8位，T1停止
TCON 工作控制寄存器，地址88H可位寻址
    TF0/TF1 溢出标志
    TR0/TR1 运行控制（1启动，0 停止）
IE 中断允许。分为EA ET0 ET1
IP 中断优先级控制，PT0 PT1

*/
//例题1 定时器0做一个50ms中断
#include <reg51.h>
void Timer0_Init(void){
    TMOD &= 0xF0;
    TMOD |= 0x01; //0000 0001
    //装入初值
    TH0 = 0x3C;
    TL0 = 0xB0;

    ET0 = 1;
    EA = 1;

    TR0 = 1;
}
void Timer0_ISR(void) interrupt 1{
    TH0 = 0x3C;
    TL0 = 0xB0;
    //业务部分

}
//例题2 用定时器1 作串口波特率发生器
//CH7 串口
//串口初始化
//
void uart_init(void)
{
    TMOD = 0x20; //0010 0000 定时器T1，工作方式2
    TH1=0xFD;//11.0592Mhz下，波特率9600bps
    TL1= 0xFD;
    PCON = 0x00;
    SCON = 0x40;//串口方式1，不允许接收
    //SCON = 0x50;//串口方式2，允许接收
    TR1 = 1;
}
void UART_Init(void)
{
    // 1. 设定定时器1工作方式2（8位自动重装），用于产生波特率
    TMOD &= 0x0F; 
    TMOD |= 0x20; 
    
    // 2. 装载波特率初值（11.0592MHz，9600波特率）
    TH1 = 0xFD;
    TL1 = 0xFD;
    
    // 3. 设定串口方式1，允许接收（REN=1）
    SCON = 0x50; 
    
    // 4. 启动定时器1
    TR1 = 1;
    
    // 5. 配置中断（收发数据建议用中断）
    ES = 1; 
    EA = 1;
}
//中断服务程序
void UART_ISR(void) interrupt 4
{
    if(RI){
        RI = 0;
        rx_buf  = SBUF;
    }
    if(TI){
        TI = 0;
    }
}
void uart_init(void)
{
    TMOD = 0x20; //0010 0000 定时器T1，工作方式2
    TH1=0xFD;//11.0592Mhz下，波特率9600bps
    TL1= 0xFD;
    PCON = 0x00;
    SCON = 0x40;//串口方式1，不允许接收
    //SCON = 0x50;//串口方式2，允许接收
    TR1 = 1;
}
void send_byte(uchar dat)
{
    SBUF = dat;
    while(!TI);
    TI = 0;
}
uchar recv_byte(void){
    uchar dat;
    REN = 1;
    while(!RI);
    dat = SBUF;
    return dat;
}
// 系统拓展
#include <reg51.h>
#define RAM_BASE ((unsigned char data *)0x0030)
#define ADC_BASE ((unsigned char xdata *)0x2000)
sbit EOC = P1^0;
void delay_us(unsigned int n){while(n--);}
unsigned char adc0809_read(unsigned char ch){
    unsigned int timeout = 0;
    unsigned char dat;
    ADC_BASE[ch] = 0x00;//写ADC地址，Y3=0，WR = 0，NOR产生一个START/ALE脉冲
    delay_us(20);
    while(!EOC){}
    dat = ADC_BASE[ch];
    return dat;
}

void main(void){
    unsigned char round,ch,dat;
    unsigned int idx = 0;
    for(round = 0;round < 10;round ++){
        for (ch = 0 ;ch<8;ch++0{
            dat = adc0809_read(ch);
            RAM_BASE[idx]=dat;
            idx ++;
        })
    }
    while(1){}
}
#define DESTINATION ((unsigned char data *)30H)
#define RAM_BASE_OUT ((unsigned char xdata*)4012H)
int main(){
    char flag = 0;
    for(int i =0;i<10;i++){
        if(RAM_BASE_OUT[i]==0x0AA)
        {
            *DESTINATION = 0x0FF;
            flag = 1;
        }
    }
    if(!flag) *DESTINATION = 0;
}


TMOD = 0x15; //0001 0101

//T=12/f_osc,t= (65536-X)*T_cy

TL1 = 0xB0;
TH1 = 0x3C;

TR1 =1;
TR0 = 1;

EA = 1;


int i_1=0;int i_0=0;
char flag0 = 1;
char flag1 = 0;
void Timer0_Init(void){
    TMOD & = 0x00;
    TMOD | = 0x05;
    TL0 = 0xFE;
    TH0 = 0xFF;
    ET0 = 1;
  

    TR0 = 1;

    EA = 1;
}
#define LED     P2;
#define SW      P1
void Timer1_ISR(void) interrupt 3{
    if(!flag1)return;
    if(++i_1<20) {
        LED = flag1?0xFF:0x00;
    }
    else{ 
        flag1=!flag1;
        i_1 = 0;
    }
}
void Timer0_ISR(void) interrupt 1{
    if(!flag0){
        TMOD &= 0xF0;
        TMOD |= 0x01; 
        TL1 = 0xB0;
        TH1 = 0x3C;
        flag1 =1;
        TR1 = 1;
        TR0 = 0;
        ET1 = 1;  
        return;
    };
    else {
        if(i_0<m){
            i++;
            TL0 = 0xFE;
            TH0 = 0xFF;
            return}
        else flag0 = 0;
    }

}


MOV R7,#00H;
MOV DPTR,#3000H
MOV R6,#00H
LOOP:
MOVX A @DPTR
CJNE A,#00H,NEXT
INC R6
NEXT:
INC DPTR
DJNZ R7,LOOP
//6
#include <reg51.h>
#define RAM_BASE_EXT ((unsigned char xdata *)0x1000)
#define RAM_BASE_INT((unsigned char data *)0x0030)

void main(void){
    unsigned char i;
    for (i = 0; i < 20;i++){
        int tmp = RAM_BASE_EXT[i];
        int tens = tmp/10;
        int ones = tmp%10;
        RAM_BASE_INT[2*i]=tens;
        RAM_BASE_INT[2*i+1]=ones;
    }
    while(1);
}
//7
#include <reg51.h>
#define KEY_PORT P1
#define SEG_PORT P0 
code unsigned char seg_code[10] = {
    0x3F, 0x06, 0x5B, 0x4F, 0x66,
    0x6D, 0x7D, 0x07, 0x7F, 0x6F
};
void delay_ms(unsigned int ms){unsigned int i,j;for(i=0;i<ms;i++)for(j = 0;j<ms;j++);}
unsigned char key_scan(void)
{
    unsigned char row,col,key = 0;
    unsigned char row_code[3] = {0xFE, 0xFD, 0xFB};
    for(row=0;row<3;row++){
        KEY_PORT = row_code[row];
        delay_ms(1);
        col = KEY_PORT & 0x38;
        if(col != 0x38){
            if (col == 0x30)key =1;
            else if(col == 0x28)key =2;
            else if(col == 0x18)key = 3;
            else key =0;
        }
        if(!key){
            key = row*3+key;
            while((KEY_PORT & 0x38)!=0x38);
        }
        break;
    }
    KEY_PORT = 0xFF;
    return key;
}
void display(unsigned char num){if(num > 9)num = 0;SEG_PORT = seg_code[num];}

void main(void){
    unsigned char k;
    KEY_PORT = 0xFF;
    display(0);
    while(1){
        k = key_scan();
        if(k>0&&k<10)display(k);
    }
}
//8
#define KEYS P1
#define LEDS P2
volatile unsigned char cnt = 0;
volatile bit flag_1s = 0;
void Timer0_ISR(void) interrupt 1{
    TL0 = 0xB0;
    TH0 = 0x3C;
    if(++cnt >=20){
        cnt = 0;
        flag_1s =1;
    }
}
void main(void){
    TMOD &= 0xF0;
    TMOD |= 0x01;
    TL0 = 0xB0;
    TH0 = 0x3C;
    ET0 = 1;
    
    EA = 1;

    TR0 = 1;
    while(1) {
        if(flag_1s){
            flag_1s = 0;
            //
            LEDS = KEYS;
        }
    }
}
//9
#define ADC_BASE ((unsigned char *xdata)0x2000)
volatile unsigned char ch = 0;
volatile unsigned char *p = (unsigned char data *)0x30;
void INT0_ISR(void) interrupt 0{
    unsigned char val;
    val = ADC_BASE[ch];
    *p++ = val;
    ch++;
    if(ch<8){
        ADC_BASE[ch] = 0;
    }else EX0 = 0;

}
void main(void)
{
    unsigned char i;
    IT0 = 1;
    EX0 = 1;
    EA = 1;
    ADC_BASE[0]=0;
    while(1);
}
MOV R0,A 
ANL A,#0F0H
MOV R1,P1
ANL R1,#0FH
ORL A,R1
MOV P1,A
MOV A,R0
#include<reg51,h>
void merge_to_P1(void){
    unsigned char a_save = ACC;
    P1=(ACC &0xF0)|(P1&0x0F);
    ACC = a_save;
}

ORG 0000H
SJMP MAIN

ORG 0030H
MAIN:
MOV A,50H
LCALL SQR
MOV R2,A
MOV A,51H
LCALL SQR 
ADD A,R2
MOV 52H,ACC
SJMP $ ;停机
SQR:
MOV DPTR,#TAB
MOVC A,@A+DPTR
RET 
TAB:
DB 00H,01H,04H,09H,10H,19H,24H,31H,40H,51H
END
//
#include<reg51.h>
#define START_RAM ((unsigned char data*) 0x50)
code unsigned char squared[10]={
    0x00H,0x01H,0x04H,0x09H,0x10H,0x19H,0x24H,0x31H,0x40H,0x51H
};

void main(void){
    unsigned char a = START_RAM[0];
    unsigned char b = START_RAM[1];
    START_RAM[2]=squared[a]+squared[b];
    while(1);
}
//
ORG 0x00H
SJMP MAIN 
ORG 0x30H
MAIN:
JB P3.0,EXIT
MOV A,40H
CJNE A,41H,COMP
;循环
MARQUEE:
MOV A,#0FEH
MOV R2,#8
LOOP_M:
JB P3.0,EXIT
MOV P1,A 
LCALL DELAY 
RL A 
DJNZ R2,LOOP_M
SJMO MAIN
COMP:
JC LESS;
MOV P1,#0AAH
LCALL DELAY 
SJMP MAIN 
LESS:
MOV P1,#0FFH
SJMP MAIN 
EXIT:
SJMP $

#include<reg51.h>
#define RAM_1 ((unsigned char data*)0x20)
#define RAM_2 ((unsigned char data*)0x30)
sbit LED0=P1^0;
sbit LED1=P1^1;
sbit LED2=P1^2;
void main(void){
    LED0 = 0;
    LED1 = 0;
    LED2 = 0;
    if(*RAM_1==*RAM_2) LED0 = 1;
    else if(*RAM_1>*RAM_2)LED1=1;
    else LED2=1;
    while(1);
}

//interrupt
//
void Timer0_ISR(void) interrupt 1{
    TL0 = 0x78;
    TH0 = 0xEC;
    P1.0 = ~P1.0;
}

void main(void){
    TL0 = 0x78;
    TH0 = 0xEC;
    TMOD = 0x01;
    ET0 = 1;
    EA = 1;
    TR0 = 1;
    while(1);
}
//查询
#include <reg51.h>

sbit P1_0 = P1^0;  // 定义P1.0引脚

void main() {
    TMOD = 0x01;   // 设置定时器0为工作方式1 (16位定时器)
    
    while(1) {
        TH0 = 0xEC; // 装载定时器初值 (65536-5000)
        TL0 = 0x78;
        TR0 = 1;    // 启动定时器0
        
        while(!TF0); // 查询等待TF0溢出置位 (5ms时间到)
        
        TR0 = 0;    // 关闭定时器
        TF0 = 0;    // 软件清零溢出标志位
        P1_0 = ~P1_0; // 翻转P1.0电平，产生方波
    }
}
//11.
#include<reg51.h>
#define RAM_EXT ((unsigned char xdata*)0x12F8)
#define RAM_INT ((unsigned char data*)0x30)
void main(void){
    unsigned char i;
    RAM_INT[16] = 0;
    for(i = 0;i <16;i++){
        RAM_INT[i]=(RAM_EXT[i]/10<<4)|(RAM_EXT[i]%10);
        if(RAM_EXT[i]>=60)RAM_INT[16]++;
    }
    while(1);
}
//12
        MOV R0,#50H
        MOV R2,#00H
        MOV R3,#08H
        MOV A,#0B6H;1011 0110
        CLR C
LOOP:   RRC A ;ROW RIGHT WITH CARRY
        JNC NEXT
        INC R2
NEXT:   DJNZ R3,LOOP
        MOV @R0,A
        INC R0
        MOV 51H,R2
//ex0,t0,ex1,t1,serial
unsigned char cnt_1 = 0;
unsigned char cnt_0 = 0;
unsigned char flag_t1 = 0;
sbit LED = P2^0;
unsigned char m = 0;
void t1_isr(void) interrupt 3{
    if(++cnt_1<10){LED = 0;}
    else if(++cnt_1 == 10){
        LED = 1;cnt_1=0;
        m = P1;
        TL0 = 0xFE;
        TH0 = 0xFE;
        TMOD = 0x05 ;//0000 0101
        ET0 = 1;
        TR0 = 1;
        TR1 = 0;
    }
}
void t0_isr(void) interrupt 1{
    TL0 = 0xFE;
    TH0 = 0xFF;
    if(cnt_0<m)cnt_0++;
    else {
        TMOD = 0x10;//0001 0000
        TH1 = 0x3C;
        TL1 = 0xB0;
        ET1 = 1;
        TR1 = 1;
        LED = 0;
        TR0 = 0;
    }
}
void main(void){
    m = P1;
    TL0 = 0xFE;
    TH0 = 0xFE;
    TMOD = 0x05 ;//0000 0101
    ET0 = 1;
    EA = 1;
    TR0 = 1;
    while(1);
}

#define RAM_6264((unsigned char xdata *)0x4000)
#define ADC_0809((unsigned char xdata *)0x2000)
unsigned char ch = 0;
unsigned char m = 0;
#include<reg51.h>
void adc_isr(void) interrupt 0{//P3.2
    if(ch>=0&&ch<=7&&m<6){
        unsigned char dat = ADC_0809[ch];
        RAM_6264[ch*m] = ADC_0809[ch];
        ADC_0809[ch] = 0;//启动adc下一路通道
        if(ch == 7){ch=0;m++;return;}
        else ch++;
    }
    else return;
}
void main(void){
    EX0 = 1;
    IT0 = 1；
    ADC_0809[ch] = 0;
    EA = 1;

    while(1);
}