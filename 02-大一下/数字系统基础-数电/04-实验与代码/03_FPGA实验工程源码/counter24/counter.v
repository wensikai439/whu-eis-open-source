module counter
(
	CLK, RSTn, Digitron_Out, DigitronCS_Out
);
	 input CLK;
	 input RSTn;	 //SW0
	 output [7:0]Digitron_Out;
	 output [5:0]DigitronCS_Out;
 
	 wire [7:0]Result;
	timing U1
(
	.CLK( CLK ) ,	// input  CLK_sig
	.RSTn( RSTn ) ,	// input  RSTn_sig
	.Result( Result ) 	// output [7:0] Result_sig
);


   act U2
(
	.CLK( CLK ) ,	// input  CLK_sig
	.Result( Result ) ,	// input [7:0] Result_sig
	.Digitron_Out( Digitron_Out ) ,	// output [7:0] Digitron_Out_sig
	.DigitronCS_Out( DigitronCS_Out ) 	// output [5:0] DigitronCS_Out_sig
);


endmodule 
	