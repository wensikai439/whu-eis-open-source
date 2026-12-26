module Buzzer_module
(
	CLK, RSTn, SecL, SecH, MinL, MinH, Buzzer_Out
);	
	 input CLK;
	 input RSTn;
	 input [3:0]SecL;		
	 input [3:0]SecH;
	 input [3:0]MinL;		
	 input [3:0]MinH;
	 output Buzzer_Out;
	 
	 parameter Di =  15'd80_000;		
	 parameter Da2 = 15'd20_000;
	 parameter Da1 = 15'd00_000;
	 
    reg [22:0]Count;
    reg [22:0]Pulse_x;
	 reg W_buzzer;
	 
	reg CLK_1HZ1=0;
	reg [24:0]Count1;
	reg [24:0]x = 0;
	always @ ( posedge CLK )
		begin 
			if( Count1 == T1HZ1 - 25'b1 )
				begin
					Count1 <= 0;
					CLK_1HZ1 <= ~CLK_1HZ1;
				end
			else
				Count1 <= Count1 + 1;
		end
    parameter T1HZ1 = 25'd250_000_000;	//frequency is 1HZ, Period is 1S
	
	always @ ( posedge CLK_1HZ1 )
	   begin
	   if(x==10000 ||( MinH == 'd5 && MinL == 'd9 && SecH == 'd5 && SecL == 'd4 ) )
		   x = 	1;
		
		else 
		    x <= x+1;
		end
	
	always @( posedge CLK )
	  begin
	       if( MinH == 'd5 && MinL == 'd9 && SecH == 'd5 && SecL == 'd5 )		//While Time = 59'55"
			  begin 
				    if(x%2 == 1)
					 begin
			         Pulse_x <= Da1;
					end
  			       else
					 begin 
		           Pulse_x <= Da2;			  
					  end	
			  end	 			
			else if( MinH == 'd5 && MinL == 'd9 && SecH == 'd5 && SecL == 'd6 )		//While Time = 59'56"
				begin 
				    if(x%2 == 1)
			         Pulse_x <= Da1;
  			       else
		           Pulse_x <= Da2;
					
			  end	 
			else if( MinH == 'd5 && MinL == 'd9 && SecH == 'd5 && SecL == 'd7 )		//While Time = 59'57"
			  begin 
				    if(x%2 == 1)
			         Pulse_x <= Da1;
  			       else
		           Pulse_x <= Da2;
					
			  end	 
			else if( MinH == 'd5 && MinL == 'd9 && SecH == 'd5 && SecL == 'd8 )		//While Time = 59'58"
				begin 
				    if(x%2 == 1)
			         Pulse_x <= Da1;
  			       else
		           Pulse_x <= Da2;
					
			  end	 
			else if( MinH == 'd5 && MinL == 'd9 && SecH == 'd5 && SecL == 'd9 )		//While Time = 59'59"
				begin 
				    if(x%2 == 1)
					 
			         Pulse_x <= Da1;
  			       else
		           Pulse_x <= Da2;
					
			  end	 
			
			else if( MinH == 0 && MinL == 0 && SecH == 0 && SecL == 0 )		//While Time = 00'00"
				Pulse_x <= Di;		//Da
			else
				Pulse_x <= 00000;
		end

	
   always @ ( posedge CLK )
		begin
			if( (Pulse_x == Di) | (Pulse_x == Da1)| (Pulse_x == Da2))
				begin
					if( Count == Pulse_x )
						begin
							Count <= 23'd0;
							W_buzzer <= ~W_buzzer;
						end
					else 
						Count <= Count + 1'b1;
				end
			else 
				begin
					W_buzzer <= 1'b1;
					Count <= 23'd0;
				end				
		end	
		
	 assign Buzzer_Out = W_buzzer;
	
endmodule