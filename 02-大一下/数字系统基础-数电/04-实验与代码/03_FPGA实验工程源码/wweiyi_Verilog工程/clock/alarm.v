module alarm (
    input clk,                // 1Hz时钟输入
    input reset,              // 复位信号
    input alarm_set,          // 闹钟设置开关
    input [1:0] alarm_time_set,   // 闹钟时间设置开关
    output reg [5:0] alarm_hour,   // 闹钟小时输出
    output reg [5:0] alarm_minute, // 闹钟分钟输出
    output reg buzz            // 蜂鸣器输出
);

// 闹钟时间设置计数器
reg [2:0] alarm_set_counter = 3'd0;

// 闹钟持续时间计时器
reg [9:0] alarm_duration_counter = 10'd0;

// 闹钟时间调整逻辑
always @(posedge clk or posedge reset) begin
    if (reset) begin
        // 当复位信号有效时，所有时间计数器清零
        alarm_hour <= 6'd0;
        alarm_minute <= 6'd0;
        alarm_duration_counter <= 10'd0;
    end else begin
        if (alarm_set) begin
            case (alarm_time_set)
                2'b00: begin // 调整小时
                    if (alarm_set_counter < 3'd2) begin
                        alarm_hour <= alarm_hour + 1;
                    end else begin
                        alarm_set_counter <= 3'd0;
                    end
                end
                2'b01: begin // 调整分钟
                    if (alarm_set_counter < 3'd2) begin
                        alarm_minute <= alarm_minute + 1;
                    end else begin
                        alarm_set_counter <= 3'd0;
                    end
                end
                default: begin
                    // 不进行任何调整
                end
            endcase
        end
    end
end

// 闹钟逻辑
always @(posedge clk or posedge reset) begin
    if (reset) begin
        buzz <= 1'b0;
    end else begin
        if (alarm_hour == hour && alarm_minute == minute && second == 6'd0) begin
            // 当达到闹钟时间时，开始报时
            buzz <= 1'b1;
            alarm_duration_counter <= 10'd0; // 重置持续时间计时器
        end else if (buzz) begin
            // 闹钟持续时间逻辑
            if (alarm_duration_counter < 10'd200) begin
                alarm_duration_counter <= alarm_duration_counter + 1; // 持续时间计数器递增
            end else begin
                buzz <= 1'b0; // 蜂鸣器停止响
            end
        end else begin
            buzz <= 1'b0;
        end
    end
end

endmodule
