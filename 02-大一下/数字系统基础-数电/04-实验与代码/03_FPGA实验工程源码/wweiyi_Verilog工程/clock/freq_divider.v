module freq_divider (
    input clk_in,             // 50MHz时钟输入
    output reg clk_out        // 1Hz时钟输出
);

reg [31:0] counter = 32'd0; // 32位计数器

// 每当时钟上升沿到来时，计数器递增
always @(posedge clk_in) begin
    counter <= counter + 1;
    if (counter >= 32'd50000000) begin
        counter <= 32'd0;      // 计数器达到50,000,000时重置
        clk_out <= ~clk_out;   // 翻转输出时钟
    end
end

endmodule
