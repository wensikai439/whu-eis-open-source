module clock
(
	CLK, RSTn, Select, LED, Number,
	Buzzer_Out, Digitron_Out, DigitronCS_Out
	
);
	 input CLK;
	 input RSTn;	//SW0
	 input Select;	//SW1
	 input Number; //SW2
	 output Buzzer_Out; 
	 output [7:0]Digitron_Out; 
	 output [5:0]DigitronCS_Out;
	 output [2:0]LED;

	 wire [3:0]SecL;		
	 wire [3:0]SecH;
	 wire [3:0]MinL;		
	 wire [3:0]MinH;
	 wire [3:0]HourL;		
	 wire [3:0]HourH;

	TimeKeeper_module U1
	(
		.CLK( CLK ) ,
		.RSTn( RSTn ) ,	
		.Select( Select ) ,
		.Number( Number ) ,
		.SecL( SecL ) ,	// output [3:0] - to U2, U3
		.SecH( SecH ) ,	// output [3:0] - to U2, U3	
		.MinL( MinL ) ,	// output [3:0] - to U2, U3	
		.MinH( MinH ) ,	// output [3:0] - to U2, U3	
		.HourL( HourL ) ,   // output [3:0] - to U2	
		.HourH( HourH ) ,	 // output [3:0] - to U2
		.LED_Out (LED) ,
	);
	
	Digitron_TimeDisplay_module U2
	(
		.CLK( CLK ) ,	
		.RSTn( RSTn ) ,	
		.Digitron_Out( Digitron_Out ) ,		// output [7:0] - to top
		.DigitronCS_Out( DigitronCS_Out ) ,		// output [5:0] - to top
		.SecL( SecL ) ,	// input [3:0] - from U1
		.SecH( SecH ) ,	// input [3:0] - from U1	
		.MinL( MinL ) ,	// input [3:0] - from U1	
		.MinH( MinH ) ,	// input [3:0] - from U1	
		.HourL( HourL ) ,   // input [3:0] - from U1	
		.HourH( HourH ) ,	  // input [3:0] - from U1	
	);

	Buzzer_module U3
	(
		.CLK( CLK ) ,	
		.RSTn( RSTn ) ,	
		.SecL( SecL ) ,	// input [3:0] - from U1	
		.SecH( SecH ) ,	// input [3:0] - from U1	
		.MinL( MinL ) ,	// input [3:0] - from U1	
		.MinH( MinH ) ,	// input [3:0] - from U1	
		.Buzzer_Out( Buzzer_Out )	// output - to top 	
	);
	
endmodule
