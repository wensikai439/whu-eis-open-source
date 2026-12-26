module num(
	input [2:0]in,
	input CLK,
	output [5:0]choose,
	output [7:0]show
);

	reg [9:0]sum;
	
	reg [3:0]num1;
	reg [3:0]num2;
	reg [3:0]num3;
	reg [3:0]num4;
	reg [3:0]num5;
	reg [3:0]num6;
	
	

	
	
	always @(posedge CLK) begin
	   sum=(297+3*in);
		num1=2;
		num2=9;
		num3=7;
		num4=(sum/100);
		num5=(sum/10)%10;
		num6=(sum%10);
	end
	
	show_num U1
	(
		.CLK(CLK) ,	// input  CLK_sig
		.num1(num1) ,	// input [3:0] num1_sig
		.num2(num2) ,	// input [3:0] num2_sig
		.num3(num3) ,	// input [3:0] num3_sig
		.num4(num4) ,	// input [3:0] num4_sig
		.num5(num5) ,	// input [3:0] num5_sig
		.num6(num6) ,	// input [3:0] num6_sig
		.choose(choose) ,	// output [5:0] choose_sig
		.show(show) 	// output [7:0] show_sig
	);
	
endmodule
