module Seller1
(
    CLK, RSTn, A, B, Y, Z
);

    input CLK;		// Clock
	 input RSTn;	// Reset SW0
	 input A;		// SW2
	 input B;		// SW1
	 output Y;
	 output Z;

	 reg [1:0] state;
	 wire [1:0] in;
	 reg [1:0] out;
	 assign in = {A,B};
	 
	 
	 parameter S0=2'b00, S1=2'b01, S2=2'b10;
	 parameter None=2'b00, Goods=2'b10, All=2'b11;
	 parameter Coin_00=2'b00, Coin_05=2'b10, Coin_10=2'b10;
	 
	 always@(posedge CLK or negedge RSTn)
		begin
			if (!RSTn)
				state <= S0;
			else if (state==S0)
				begin
					if (in==Coin_00)
						state <= S0;
					else if(in==Coin_05)
						state <= S1;
					else if (in==Coin_10)
						state <= S2;
					else
						state <= S0;
				end
			else if (state == S1)
				begin
					if (in==Coin_00)
						state <= S1;
					else if(in==Coin_05)
						state <= S2;
					else if (in==Coin_10)
						state <= S0;
					else
						state <= S0;
				end
			else if (state == S2)
				begin
					if (in==Coin_00)
						state <= S2;
					else if(in==Coin_05)
						state <= S0;
					else if (in==Coin_10)
						state <= S0;
					else
						state <= S0;
				end
		end
		
	always@(state or in)
		begin
			if (state==S0)
				out = None;
			else if (state==S1)
				begin
					if (in==Coin_00||in==Coin_05)
						out = None;
					else if (in==Coin_10)
						out = Goods;
					else
						out=None;
				end
			else if (state==S2)
				begin
					if (in==Coin_00)
						out = None;
					else if (in==Coin_05)
						out = Goods;
					else if (in==Coin_10)
						out = All;
					else
						out = None;
				end
		end
		
	 assign Y = out[1];	//LED[0], Give Goods
	 assign Z = out[0];	//LED[1], Give Money

		
endmodule