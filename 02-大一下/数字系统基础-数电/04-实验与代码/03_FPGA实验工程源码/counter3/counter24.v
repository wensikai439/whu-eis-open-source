module counter24
(
	CLK, RSTn, Digitron_Out, DigitronCS_Out
);
	 input CLK;
	 input RSTn;	 //SW0
	 output [7:0]Digitron_Out;
	 output [5:0]DigitronCS_Out;
         
	 wire [15:0]Result;
	 
	Accumulator_module U1
	(
		.CLK( CLK ) ,	
		.RSTn( RSTn ) ,	 
		.Result( Result )		// output [7:0] - to U2	 	
	);	 
	
	Digitron_NumDisplay_module U2
(
	.CLK( CLK ) ,	// input  CLK_sig
	.Result( Result ) ,	// input [11:0] Result_sig
	.Digitron_Out( Digitron_Out ) ,	// output [7:0] Digitron_Out_sig
	.DigitronCS_Out( DigitronCS_Out ) 	// output [5:0] DigitronCS_Out_sig
);


endmodule 
	