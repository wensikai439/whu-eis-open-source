module check
(
		light, error
);

	input [2:0] light;
	output error;
	wire [7:0] code;
	
	Decoder (light,code);
	assign error= code[0] | code[3] | code[5] | code[6] | code[7];


endmodule
	