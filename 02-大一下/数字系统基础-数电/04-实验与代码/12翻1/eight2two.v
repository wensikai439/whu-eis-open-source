module eight2two
(
		CLK, Y, LED
);

		input CLK;
		output Y;
		output [3:0] LED
		
		reg [3:0] out_tmp;
		reg Y_tmp;
		
		
		always @ (posedge CLK)
			begin
				if (out_tmp == 4'b1101)
					begin
						out_tmp = 4'b0001;
						Y_tmp = 1'b1;
					end
				else 
					out_tmp = out_tmp + 4'b0001;				
			end
			
		assign LED=out_tmp; 
		assign Y=Y_tmp;
		
endmodule 