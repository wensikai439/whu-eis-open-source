module Traffic_Light
(
		SW, LED_Out
);

	input [2:0]SW;
	output LED_Out;

	check check_inst
(
	.light(SW) ,	// input [2:0] light_sig
	.error(LED_Out) 	// output  error_sig
);

	
endmodule 