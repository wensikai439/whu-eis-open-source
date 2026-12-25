module sorcecode
(
		CLK, X, Y
);

		input CLK;
		input [7:0] X;
		output reg [2:0] Y;
		integer i;
		
		always @ ( posedge CLK )
			begin 
				Y <= 'b0;
				for( i = 0; i < 8; i = i+1 )
					if( X[i] == 1 )
						begin 
							Y <= i;
						end
			end
endmodule 
