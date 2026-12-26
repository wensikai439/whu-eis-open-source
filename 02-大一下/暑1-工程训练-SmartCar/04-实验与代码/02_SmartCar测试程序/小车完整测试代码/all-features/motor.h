#ifndef __MOTOR_H__
#define __MOTOR_H__

extern unsigned int left_pulse;
extern unsigned int right_pulse;

void motor_init(void);  //初始化
void motor_set_PWM(int left, int right);  //设定电机PWM(0~255)
void motor_step(int left, int right, int step_left = 0, int step_right = 0);  //设定小车运行状态(左侧速度,右侧速度,左侧转动圈数(12:1),右侧转动圈数)
#endif
