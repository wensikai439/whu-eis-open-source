module calculate (
   input [2:0]num_in,
	input clk,
	output[5:0] digcs,
	output[6:0] digsig
	);
  reg [9:0]num;
  reg [3:0]num1;
  reg [3:0]num2;
  reg [3:0]num3;
  reg [3:0]numx1;
  reg [3:0]numx2;
  reg [3:0]numx3;
  always@(posedge clk)
  begin 
  num<=3*num_in+297;
  numx1<=num%10;//result ge
  numx2<=(num/10)%10;//result shi
  numx3<=num/100;//result bai
  num3<=2;
  num2<=9;
  num1<=7;
  end
  shownum shownum_inst
(
	.clk(clk) ,	// input  clk_sig
	.num1(num1) ,	// input [3:0] num1_sig
	.num2(num2) ,	// input [3:0] num2_sig
	.num3(num3) ,	// input [3:0] num3_sig
	.numx1(numx1) ,	// input [3:0] numx1_sig
	.numx2(numx2) ,	// input [3:0] numx2_sig
	.numx3(numx3) ,	// input [3:0] numx3_sig
	.digcs(digcs) ,	// output [5:0] digcs_sig
	.digsig_out(digsig_out)	// output [6:0] digsig_out_sig
);

endmodule