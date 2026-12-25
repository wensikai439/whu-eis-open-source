module Decoder
(
		X,Y
);

	input [2:0] X;
	output [7:0] Y;
	
	assign Y[0]= ~X[2] & ~X[1] & ~X[0];
	assign Y[1]= ~X[2] & ~X[1] & X[0];
	assign Y[2]= ~X[2] & X[1] & ~X[0];
	assign Y[3]= ~X[2] & X[1] & X[0];
	assign Y[4]= X[2] & ~X[1] & ~X[0];
	assign Y[5]= X[2] & ~X[1] & X[0];
	assign Y[6]= X[2] & X[1] & ~X[0];
	assign Y[7]= X[2] & X[1] & X[0];
	
endmodule