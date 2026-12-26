module shownum
(
  input clk,
  input [3:0]num1,
  input [3:0]num2,
  input [3:0]num3,
  input [3:0]numx1,
  input [3:0]numx2,
  input [3:0]numx3,
  output reg [5:0]digcs,
  output reg [6:0]digsig_out
);
  reg clk_div;
  reg [9:0]flg;
  reg [3:0]num;
  initial begin digcs = 6'b011111;flg=0;clk_div=0;end
  always@(posedge clk)
	begin
		case(num)
		4'b0000:digsig_out=7'b0111111;//0
		4'b0001:digsig_out=7'b0000110;//1
		4'b0010:digsig_out=7'b1011011;//2
		4'b0011:digsig_out=7'b1001111;//3
		4'b0100:digsig_out=7'b1100110;//4
		4'b0101:digsig_out=7'b1101101;//5
		4'b0111:digsig_out=7'b0000111;//7
		4'b1000:digsig_out=7'b1111111;//8
		4'b1001:digsig_out=7'b1101111;//9
		default:digsig_out=7'b1111101;//6
		endcase
	end
	
	always@(posedge clk_div)
		begin
			case(digcs)
			6'b011111:begin num<=numx1;digcs<=6'b111110;end//ge
			6'b111110:begin num<=numx2;digcs<=6'b111101;end//shi
			6'b111101:begin num<=numx3;digcs<=6'b111011;end//bai
			6'b111011:begin num<=num1;digcs<=6'b110111;end//9
			6'b110111:begin num<=num2;digcs<=6'b101111;end//0
			6'b101111:begin num<=num3;digcs<=6'b011111;end//4
			default :begin num<=numx1;digcs<=6'b111110;end
			endcase
		end
	always@(posedge clk)flg=flg+1;
	always@(posedge flg[9])clk_div=~clk_div;
endmodule