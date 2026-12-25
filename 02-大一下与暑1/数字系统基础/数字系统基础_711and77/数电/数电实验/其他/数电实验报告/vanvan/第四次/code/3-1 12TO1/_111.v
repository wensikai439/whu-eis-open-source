module _111
(
		CLK, Y, LED
);

		input CLK;
		output Y;
		output [3:0] LED;
		
		reg [3:0] out_tmp;
		reg Y_tmp;
		reg [24:0] Count;
		reg CLK_1HZ=0;
		parameter T1HZ=25'd25_000_000;
		
		always @ (posedge CLK)
			begin
				if (Count == T1HZ-25'b1)
					begin
						Count=0;
						CLK_1HZ<=~CLK_1HZ;
					end
				else
					Count <= Count +1;
			end
		
		always @ (posedge CLK_1HZ)
			begin
				if (out_tmp == 4'b1100)
					begin
						out_tmp = 4'b0001;
						Y_tmp = 1'b1;
					end
				else 
					begin
						Y_tmp = 1'b0;
						out_tmp = out_tmp + 4'b0001;
					end
			end
			
		assign LED=out_tmp; 
		assign Y=Y_tmp;
		
endmodule 