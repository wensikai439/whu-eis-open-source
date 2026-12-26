module add
(
		X,X1,in,out,ans
);

		input [2:0] X;
		input [3:0] X1;
		input in;
		output [4:0] ans;
		output out;
				
		assign {out, ans} = X+X1+in;
	
endmodule
