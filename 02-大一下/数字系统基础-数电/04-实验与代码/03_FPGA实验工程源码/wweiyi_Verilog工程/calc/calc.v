module calc (
   input [2:0]in,
	input CLK,
	output[5:0] choose,
	output[6:0] show
	);
  reg [9:0]sum;
  reg [3:0]ans1;
  reg [3:0]ans2;
  reg [3:0]ans3;
  reg [3:0]ans4;
  reg [3:0]ans5;
  reg [3:0]ans6;
  always@(posedge CLK)
  begin 
  sum<=3*in+297;
  ans4<=sum%10;
  ans5<=(sum/10)%10;
  ans6<=sum/100;
  ans3<=2;
  ans2<=9;
  ans1<=7;
  end

  shownum shownum_inst
(
	.CLK(CLK) ,	// input  CLK_sig
	.ans1(ans1) ,	// input [3:0] ans1_sig
	.ans2(ans2) ,	// input [3:0] ans2_sig
	.ans3(ans3) ,	// input [3:0] ans3_sig
	.ans4(ans4) ,	// input [3:0] ans4_sig
	.ans5(ans5) ,	// input [3:0] ans5_sig
	.ans6(ans6) ,	// input [3:0] ans6_sig
	.choose(choose) ,	// output [5:0] choose_sig
	.show(show) 	// output [6:0] show_sig
);
  
endmodule