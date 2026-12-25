module trans
(
		SW, Control, Dig_Out, DigCS_Out, CLK
);

		input CLK;
		input [3:0] SW;
		input Control;
		output [7:0] Dig_Out;
		output [3:0] DigCS_Out;
		wire [3:0] ans;
		
eight2two eight2two_inst
(
	.in(SW) ,	// input [3:0] in_sig
	.out(ans) ,	// output [3:0] out_sig
	.C(Control) ,	// input  C_sig
	.CLK(CLK) 	// input  CLK_sig
);

Dig_Display Dig_Display_inst
(
	.CLK(CLK) ,	// input  CLK_sig
	.ans(ans) ,	// input [3:0] ans_sig
	.Dig_Out(Dig_Out) ,	// output [7:0] Dig_Out_sig
	.DigCS_Out(DigCS_Out) 	// output [5:0] DigCS_Out_sig
);
		
		
endmodule 