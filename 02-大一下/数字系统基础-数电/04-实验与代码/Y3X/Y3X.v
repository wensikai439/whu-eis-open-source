module Y3X
(
		SW, CLK, Dig_Out, DigCS_Out
);

	input CLK;
	input [2:0] SW;
	output [7:0] Dig_Out;
	output [2:0] DigCS_Out;
	
	wire [4:0] ans;
	
	
multiply multiply_inst
(
	.X(SW) ,	// input [2:0] X_sig
	.Y(ans) 	// output [4:0] Y_sig
);

Dig_Display Dig_Display_inst
(
	.CLK(CLK) ,	// input  CLK_sig
	.ans(ans) ,	// input [4:0] ans_sig
	.Dig_Out(Dig_Out) ,	// output [7:0] Dig_Out_sig
	.DigCS_Out(DigCS_Out) 	// output [2:0] DigCS_Out_sig
);

	
endmodule
	