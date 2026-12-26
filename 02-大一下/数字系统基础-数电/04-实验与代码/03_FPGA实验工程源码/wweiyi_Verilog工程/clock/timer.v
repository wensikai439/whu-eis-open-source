module timer (
    input clk,                // 1Hz时钟输入
    input reset,              // 复位信号
    input [1:0] time_set,     // 时间设置开关
    input time_adjust,        // 时间调整信号
    output reg [5:0] hour,    // 小时输出
    output reg [5:0] minute,  // 分钟输出
    output reg [5:0] second   // 秒钟输出
);

// 秒、分钟和小时计数器
reg [5:0] second_counter = 6'd0;
reg [5:0] minute_counter = 6'd0;
reg [5:0] hour_counter = 6'd0;

// 计时逻辑
always @(posedge clk or posedge reset) begin
    if (reset) begin
        // 当复位信号有效时，所有计数器清零
        second_counter <= 6'd0;
        minute_counter <= 6'd0;
        hour_counter <= 6'd0;
    end else begin
        // 正常计时逻辑
        if (second_counter < 6'd59) begin
            second_counter <= second_counter + 1;
        end else begin
            second_counter <= 6'd0;
            if (minute_counter < 6'd59) begin
                minute_counter <= minute_counter + 1;
            end else begin
                minute_counter <= 6'd0;
                if (hour_counter < 6'd23) begin
                    hour_counter <= hour_counter + 1;
                end else begin
                    hour_counter <= 6'd0;
                end
            end
        end
    end
end

// 边沿检测逻辑
reg time_adjust_edge;
always @(posedge clk or posedge reset) begin
    if (reset) begin
        time_adjust_edge <= 1'b0;
    end else begin
        time_adjust_edge <= time_adjust;
    end
end

// 时间调整逻辑
always @(posedge clk) begin
    if (time_adjust_edge && !time_adjust) begin
        case (time_set)
            2'b00: begin // 调整小时
                if (hour_counter < 6'd23) begin
                    hour_counter <= hour_counter + 1;
                end else begin
                    hour_counter <= 6'd0;
                end
            end
            2'b01: begin // 调整分钟
                if (minute_counter < 6'd59) begin
                    minute_counter <= minute_counter + 1;
                end else begin
                    minute_counter <= 6'd0;
                end
            end
            2'b10: begin // 调整秒钟
                if (second_counter < 6'd59) begin
                    second_counter <= second_counter + 1;
                end else begin
                    second_counter <= 6'd0;
                end
            end
            default: begin
                // 不进行任何调整
            end
        endcase
    end
end

// 输出当前时间
always @(*) begin
    hour = hour_counter;
    minute = minute_counter;
    second = second_counter;
end

endmodule
