module TimeKeeper_module
(
	CLK, RSTn, Select, Number,
	SecL, SecH, MinL, MinH, HourL, HourH, LED_Out
);
	 input CLK;
	 input RSTn;
	 input Select;					//Time mode
	 input Number;					//Time Number
	 output [2:0] LED_Out;
	 output reg [3:0]SecL;		//Second
	 output reg [3:0]SecH;
	 output reg [3:0]MinL;		//Minute
	 output reg [3:0]MinH;
	 output reg [3:0]HourL;		//Hour
	 output reg [3:0]HourH;
	
	 reg [2:0]LED;
	 reg CLK_1HZ=0;
	 reg [2:0]Mode=0;
	 reg [24:0]Count;
	 reg MinFlag=1'b0;
	 reg HourFlag=1'b0;
	 reg NumberFlag=1'b0;
	 //parameter T1HZ = 25'd25_000_000;	//frequency is 1HZ, Period is 1S
	 parameter T1HZ = 25'd3_125_000;	//frequency is 8HZ, Period is 0.125S

	always @ ( posedge CLK)
		begin 
			if( Count == T1HZ - 25'b1 )
				begin
					Count <= 0;
					CLK_1HZ <= ~CLK_1HZ;
				end
			else
				Count <= Count + 1;
		end
	
	always @ ( posedge CLK_1HZ or negedge RSTn)
		begin
			if( !RSTn )
				begin 
					SecL <= 0;
					SecH <= 0;
					MinL <= 0;
					MinH <= 0;
					HourL <= 0;
					HourH <= 0;
					LED = 0;
					Mode <= 0;
					MinFlag = 0;
					HourFlag = 0;
					NumberFlag = 0;
				end
			else
				begin
					if (Select == 0)
						LED = 0;
					if (Select == 0 && Mode == 2'b11 && HourFlag == 1'b1)
						begin
							HourFlag = 1'b0;
							Mode = 2'b00;
						end
					else if (Select == 1 && Mode == 2'b00)
						Mode = 2'b01;
					else if (Select == 0 && Mode == 2'b01)
						Mode = 2'b10;
					else if (Select == 0 && Mode == 2'b10 && MinFlag == 1'b1)
						begin
							MinFlag = 1'b0;
							Mode = 2'b11;
						end

					if( Select == 1 && Mode == 2'b11 )		//Adjust Hour
						begin 
							HourFlag = 1'b1;
							LED=3'b100;
							if (Number == 1 && NumberFlag == 1'b0)
								begin
									HourL <= HourL + 1;
									if( HourH == 'd2 && HourL == 'd3 )
										begin
											HourL <= 0;
											HourH <= 0;
										end
									else if (HourL == 9)
										begin
											HourL <= 0;
											HourH <= HourH + 1;
										end
									NumberFlag = 1'b1;
								end
							else if (Number == 0)
								NumberFlag = 1'b0;
						end
					else if( Select == 1 && Mode == 2'b10 ) 		//Adjust Minute
						begin
							MinFlag = 1'b1;
							LED=3'b010;
							if (Number == 1 && NumberFlag == 1'b0)
								begin
									MinL <= MinL + 1;
									if( MinH == 'd5 && MinL == 'd9 )
										begin
											MinL <= 0;
											MinH <= 0;
										end
									else if (MinL == 9)
										begin
											MinL <= 0;
											MinH <= MinH + 1;
										end
									NumberFlag = 1'b1;
								end
							else if (Number == 0)
								NumberFlag = 1'b0;
						end
					else if (Select == 1 && Mode == 2'b01)			//Adjust Second
						begin
							LED <= 3'b001;
							if (Number == 1 && NumberFlag == 1'b0)
								begin
									SecL <= SecL + 1;
									if( SecH == 'd5 && SecL == 'd9 )
									begin
										SecL <= 0;
										SecH <= 0;
									end
									else if (SecL == 9)
										begin
											SecL <= 0;
											SecH <= SecH + 1;
										end
									NumberFlag = 1'b1;
								end
							else if (Number == 0)
								NumberFlag = 1'b0;
						end
					else if( Mode == 2'b00 && SecL == 'd9 )		//Clock is Working
						begin 
							SecL <= 0;
							if( SecH == 'd5 )
								begin
									SecH <= 0;
									if( MinL == 'd9 )
										begin
											MinL <= 0;
											if( MinH == 'd5 )
												begin
													MinH <= 0;
													if( HourL == 'd9 )
														begin
															HourL <= 0;
															HourH <= HourH + 1;
														end
													else if( HourH == 'd2 && HourL == 'd3 )
														begin
															HourL <= 0;
															HourH <= 0;
														end
													else
														HourL <= HourL + 1;
												end
											else
												MinH <= MinH + 1;
										end
									else
										MinL <= MinL + 1;
								end
							else
								SecH <= SecH + 1;
						end
					else if (Mode == 2'b00)
						SecL <= SecL + 1;					
				end
		end
	assign LED_Out = LED;

endmodule