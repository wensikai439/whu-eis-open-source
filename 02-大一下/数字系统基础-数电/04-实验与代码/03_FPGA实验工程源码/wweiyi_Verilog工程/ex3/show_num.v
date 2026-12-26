module show_num(
	input CLK,
   input [3:0]num1,
	input [3:0]num2,
	input [3:0]num3,
	input [3:0]num4,
	input [3:0]num5,
	input [3:0]num6,
	output reg [5:0]choose,
	output reg [7:0]show
);

	reg [3:0]num;
	reg [9:0]Count;
	reg [0:0]operate;
	
	
	parameter _0 = 8'b0011_1111, 
             _1 = 8'b0000_0110, 
             _2 = 8'b0101_1011,
	          _3 = 8'b0100_1111, 
             _4 = 8'b0110_0110, 
             _5 = 8'b0110_1101,
				 _6 = 8'b0111_1101, 
             _7 = 8'b0000_0111, 
             _8 = 8'b0111_1111,
		       _9 = 8'b0110_1111;
	
	
	
	always @(num) begin
	
		case(num)
			1'd0: show=_0;
			1'd1:	show=_1;
			1'd2: show=_2;
			1'd3: show=_3;
			1'd4: show=_4;
			1'd5: show=_5;
			1'd6: show=_6;
			1'd7: show=_7;
			1'd8: show=_8;
			default: show=_9;
		endcase
		
	end
	
	
	always @(posedge operate) begin
	
		case(choose)
			6'b011111: begin num<=num3; choose<=6'b111110; end
			6'b111110: begin num<=num2; choose<=6'b111101; end
			6'b111101: begin num<=num1; choose<=6'b111011; end
			6'b111011: begin num<=num6; choose<=6'b110111; end
			6'b110111: begin num<=num5; choose<=6'b101111; end
			6'b101111: begin num<=num4; choose<=6'b011111; end
			default:   begin num<=_0;   choose<=6'b011111; end
		endcase
	
	
	end
	
	always @(posedge CLK) begin
		Count=Count+1;
	end
	
	always @(Count==(10'b1111111111)) begin
		Count<=0;
		operate=~operate;
	end

endmodule

	