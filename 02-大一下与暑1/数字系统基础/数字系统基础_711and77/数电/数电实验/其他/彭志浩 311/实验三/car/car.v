`define nomal 2'b00
`define right 2'b01
`define left 2'b10
`define break 2'b11

module car(CLK,mode,led);
	input CLK,mode[1:0];
	output led[2:0];
	reg [26:0]times;
	reg [5:0]led;
	wire [1:0]mode;
  
   initial times = 0;
	always @ (posedge CLK)  
      begin  
      if(times == 100000000)
        times <= 18'b0;
		else
			times <= times + 18'b1;
	end
	
	always @(*)begin
		case(mode)
			`nomal:
				led=6'b0;
			`right:
				if(times<25000000)
					led=6'b000100;
				else if(times>=25000000&times<=50000000)
					led=6'b000010;
				else
					led=6'b000001;
			`left:
			if(times<25000000)
					led=6'b001000;
				else if(times>=25000000&times<=50000000)
					led=6'b010000;
				else
					led=6'b100000;
			`break:
			if(times<37500000)
					led=6'b111111;
				else
					led=6'b000000;
			default:
				led=6'b000000;
		endcase
	end
endmodule 