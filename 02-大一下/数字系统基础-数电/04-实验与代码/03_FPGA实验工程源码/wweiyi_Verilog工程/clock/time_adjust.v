module time_adjust (
    input clk,                // 1Hz时钟输入
    input reset,              // 复位信号
    input [1:0] time_set,     // 时间设置开关
    output reg [5:0] hour,    // 小时输出
    output reg [5:0] minute,  // 分钟输出
    output reg [5:0] second   // 秒钟输出
);

// 时间调整计数器
reg [2:0] adjust_counter = 3'd0;

// 时间调整逻辑
always @(posedge clk or posedge reset) begin
    if (reset) begin
        // 当复位信号有效时，所有时间计数器清零
        hour <= 6'd0;
        minute <= 6'd0;
        second <= 6'd0;
    end else begin
        // 正常计时逻辑
        if (second < 6'd59) begin
            second <= second + 1;
        end else begin
            second <= 6'd0;
            if (minute < 6'd59) begin
                minute <= minute + 1;
            end else begin
                minute <= 6'd0;
                if (hour < 6'd23) begin
                    hour <= hour + 1;
                end else begin
                    hour <= 6'd0;
                end
            end
        end
    end
end

// 校时逻辑
always @(posedge clk or posedge reset) begin
    if (reset) begin
        adjust_counter <= 3'd0;
    end else begin
        if (time_set[0] && !time_set[1]) begin
            // 调整小时
            if (adjust_counter < 3'd2) begin
                hour <= hour + 1;
            end else begin
                adjust_counter <= 3'd0;
            end
        end else if (time_set[1] && !time_set[0]) begin
            // 调整分钟
            if (adjust_counter < 3'd2) begin
                minute <= minute + 1;
            end else begin
                adjust_counter <= 3'd0;
            end
        end else if (time_set[1] && time_set[0]) begin
            // 调整秒钟
            if (adjust_counter < 3'd2) begin
                second <= second + 1;
            end else begin
                adjust_counter <= 3'd0;
            end
        end
    end
end

endmodule
