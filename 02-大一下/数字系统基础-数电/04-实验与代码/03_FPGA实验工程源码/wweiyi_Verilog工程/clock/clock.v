module clock (
    input clk,                // 50MHz时钟输入
    input reset,              // 复位信号
    input mode_select,        // 模式选择（计时或闹钟）
    input [1:0] time_set,     // 时间设置开关
    input alarm_set,          // 闹钟设置开关
    output [6:0] segements,   // 数码管输出
    output [5:0] anodes,      // 数码管选通信号
    output buzz               // 蜂鸣器输出
);

// 中间信号定义
// 中间信号定义
// 时钟信号
wire clk_1hz;               // 1Hz时钟信号，用于计时

// 计时器相关信号
reg [5:0] hour;             // 小时
reg [5:0] minute;           // 分钟
reg [5:0] second;           // 秒钟

// 日期显示相关信号
reg [7:0] year;             // 年
reg [3:0] month;            // 月
reg [3:0] day;              // 日



// 分频器模块
freq_divider fd (
    .clk_in(clk),
    .clk_out(clk_1hz)
);

// 计时器模块
timer tm (
    .clk(clk_1hz),
    .reset(reset),
    .time_set(time_set),
    .hour(hour),
    .minute(minute),
    .second(second)
);

// 日期显示模块
date_display dd (
    .clk(clk_1hz),
    .reset(reset),
    .year(year),
    .month(month),
    .day(day)
);

// 校时模块
time_adjust ta (
    .clk(clk_1hz),
    .reset(reset),
    .time_set(time_set),
    .hour(hour),
    .minute(minute),
    .second(second),
    .year(year),
    .month(month),
    .day(day)
);

// 整点报时模块
hourly_chime hc (
    .clk(clk_1hz),
    .hour(hour),
    .minute(minute),
    .buzz(buzz)
);

// 闹钟模块
alarm al (
    .clk(clk_1hz),
    .reset(reset),
    .alarm_set(alarm_set),
    .hour(hour),
    .minute(minute),
    .second(second),
    .buzz(buzz)
);

// 数码管显示模块
shownum ssd (
    .CLK(clk_1hz),
    .ans1(hour/10),         // 小时十位
    .ans2(hour%10),         // 小时个位
    .ans3(minute/10),       // 分钟十位
    .ans4(minute%10),       // 分钟个位
    .ans5(second/10),       // 秒钟十位
    .ans6(second%10),       // 秒钟个位
    .choose(anodes),
    .show(segements)
);

// 其他逻辑
// ...

endmodule
