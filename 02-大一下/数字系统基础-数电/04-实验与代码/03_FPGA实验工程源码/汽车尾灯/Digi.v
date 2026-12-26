module Dig_Display
(
		CLK, ans, Dig_Out, DigCS_Out
);


		input CLK;
		input [4:0] ans;
		output [7:0] Dig_Out;
		output [2:0] DigCS_Out;
		parameter _0 = 8'b0011_1111, _1 = 8'b0000_0110, _2 = 8'b0101_1011,
					 _3 = 8'b0100_1111, _5 = 8'b0110_1101, _6 = 8'b0111_1101,  
					 _8 = 8'b0111_1111, _9 = 8'b0110_1111;
		parameter Time = 8'd200;
		reg [7:0] Count, Dig_Out1;
		reg [2:0] DigCS_Out1;
		
		always @ (posedge CLK)
			begin
				if (Count == Time)
					begin
						Count <= 8'd0;
						DigCS_Out1 = {1'b1, DigCS_Out1[0], DigCS_Out1[1]};
						if (DigCS_Out1 == 3'b100)
							DigCS_Out1 = 3'b110;
						case (DigCS_Out1)
							3'b110: 	
								case (ans)
									5'b00000: Dig_Out1 = _0;
									5'b00011: Dig_Out1 = _3;
									5'b00110: Dig_Out1 = _6;
									5'b01001: Dig_Out1 = _9;
									5'b01100: Dig_Out1 = _2;
									5'b10010: Dig_Out1 = _8;
									5'b01111: Dig_Out1 = _5;
									5'b10101: Dig_Out1 = _1;
								endcase
							3'b101: 
								case (ans)
									5'b00000: Dig_Out1 = _0;
									5'b00011: Dig_Out1 = _0;
									5'b00110: Dig_Out1 = _0;
									5'b01001: Dig_Out1 = _0;
									5'b01100: Dig_Out1 = _1;
									5'b10010: Dig_Out1 = _1;
									5'b01111: Dig_Out1 = _1;
									5'b10101: Dig_Out1 = _2;
								endcase								
						endcase 
					end
				else
					Count <= Count + 1'b1;
			end
			
			assign Dig_Out	= Dig_Out1;
			assign DigCS_Out = DigCS_Out1;

endmodule 