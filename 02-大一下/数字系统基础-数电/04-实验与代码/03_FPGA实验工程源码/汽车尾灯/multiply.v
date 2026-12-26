module multiply
(
		X, Y
);


	input [2:0] X;
	output [4:0] Y;
	
	wire [3:0] X1;
	wire Y1;
	
	assign X1 = X<<1;
	add (X,X1,5'b00000,Y1,Y);
	
endmodule 