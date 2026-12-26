module Dig_Display
(
		CLK, ans,  Dig_Out, DigCS_Out
);

		input CLK;
		input [3:0]ans; 
		//input Y;
		output [7:0] Dig_Out;
		output [5:0] DigCS_Out;
		parameter Time = 8'd200;
		parameter _0 = 8'b0011_1111, _1 = 8'b0000_0110;
		
		reg [7:0] Count;
		reg [3:0] Number;
		reg [7:0] Dig_Out1;
		reg [5:0] DigCS_Out1;
		
		always @ ( posedge CLK )
			begin
				if( Count == Time )
					begin
						Count <= 8'd0;
						
						if(DigCS_Out1 === 6'b11_1110)
							DigCS_Out1 = 6'b11_1101;
						else if(DigCS_Out1 === 6'b11_1101)
							DigCS_Out1 = 6'b11_1011;
						else if(DigCS_Out1 === 6'b11_1011)
							DigCS_Out1 = 6'b11_0111;
						else if(DigCS_Out1 === 6'b11_0111)
							DigCS_Out1 = 6'b11_1110;
						else
							DigCS_Out1 = 6'b11_1110;
							
						case(DigCS_Out1)
							6'b11_1110: Number = ans[0]; //Display ResultL
							6'b11_1101: Number = ans[1]; //Display ResultH
							6'b11_1011: Number = ans[2]; //Display
							6'b11_0111: Number = ans[3];
							//6'b01_1111: Number = Y;
						endcase
						
						case(Number)
							2'd0: Dig_Out1 = _0;
							2'd1: Dig_Out1 = _1;
							default: Dig_Out1 = 8'b1111_1111;
						endcase
					end
				else
					Count <= Count + 1'b1;
			end
			
assign Dig_Out = Dig_Out1;
assign DigCS_Out = DigCS_Out1;

endmodule
