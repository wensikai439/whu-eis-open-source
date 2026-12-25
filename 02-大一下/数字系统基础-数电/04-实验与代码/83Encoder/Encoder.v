module Encoder
(
		CLK, Sw, ans, Dig_Out, DigCS_Out
);
		input CLK;
		input [7:0] Sw;
		output [2:0] ans;
		output [7:0] Dig_Out;
		output [5:0] DigCS_Out; 

sorcecode sorcecode_inst
(
	.CLK(CLK) ,	// input  CLK_sig
	.X(Sw) ,	// input [7:0] X_sig
	.Y(ans) ,	// output [2:0] Y_sig
);

Dig_Display Dig_Display_inst
(
	.CLK(CLK) ,	// input  CLK_sig
	.ans(ans) ,	// input [2:0] ans_sig
	.Dig_Out(Dig_Out) ,	// output [7:0] Dig_Out_sig
	.DigCS_Out(DigCS_Out) 	// output [5:0] DigCS_Out_sig
);


		
endmodule 
