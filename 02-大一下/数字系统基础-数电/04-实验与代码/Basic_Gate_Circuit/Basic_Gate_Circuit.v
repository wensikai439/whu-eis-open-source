module Basic_Gate_Circuit
(
	SW, LED_Out
);

	input [1:0] SW;
	output [7:0] LED_Out;
	
	sorcecode sorcecode_inst
(
	.SW(SW) ,	// input [1:0] SW_sig
	.LED_Out(LED_Out) 	// output [7:0] LED_Out_sig
);

		
endmodule