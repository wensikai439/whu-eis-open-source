module cschoose (position,csout);
input [2:0] position;
output reg [5:0]csout;

always @(position) begin 
    case (position)
	  3'd0:csout=6'b011111;
	  3'd1:csout=6'b101111;
	  3'd2:csout=6'b110111;
	  3'd3:csout=6'b111011;
	  3'd4:csout=6'b111101;
	  3'd5:csout=6'b111110;
	  default:csout=6'b111111;
	  
	  endcase
	  end
endmodule