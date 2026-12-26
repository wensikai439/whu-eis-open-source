module hourly_chime (
    input clk,                // 1Hz时钟输入
    input reset,              // 复位信号
    input [5:0] hour,         // 小时输入
    input [5:0] minute,       // 分钟输入
    output reg buzz            // 蜂鸣器输出
);

// 报时逻辑
reg [3:0] chime_counter = 4'd0;
reg [2:0] chime_interval_counter = 3'd0;
reg chime_on = 1'b0;

// 初始化
initial begin
    buzz <= 1'b0;
end

// 报时逻辑
always @(posedge clk or posedge reset) begin
    if (reset) begin
        // 当复位信号有效时，所有计数器清零
        chime_counter <= 4'd0;
        chime_interval_counter <= 3'd0;
        chime_on <= 1'b0;
    end else begin
        if (hour == 6'd0 && minute == 6'd0) begin
            // 当达到整点时，开始报时
            chime_counter <= 4'd0;
            chime_interval_counter <= 3'd0;
            chime_on <= 1'b1;
        end else if (chime_on) begin
            // 报时逻辑
            if (chime_counter < 4'd3) begin
                chime_counter <= chime_counter + 1;
                buzz <= 1'b1; // 蜂鸣器响
            end else if (chime_interval_counter < 3'd2) begin
                chime_interval_counter <= chime_interval_counter + 1;
                buzz <= 1'b0; // 蜂鸣器停
            end else begin
                chime_on <= 1'b0;
                chime_counter <= 4'd0;
                chime_interval_counter <= 3'd0;
            end
        end
    end
end

endmodule
