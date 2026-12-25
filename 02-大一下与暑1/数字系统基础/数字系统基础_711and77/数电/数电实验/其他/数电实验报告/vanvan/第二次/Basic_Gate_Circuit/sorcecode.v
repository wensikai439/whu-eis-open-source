module sorcecode
(
	SW, LED_Out
);

	input [1:0] SW;
	output [7:0] LED_Out;
	reg [7:0] rLED_Out;
	
	always @ (SW[0] or SW[1])
		begin
			rLED_Out[0] <= SW[0] & SW[1];		//与门
			rLED_Out[1] <= SW[0] | SW[1];		//或门
			rLED_Out[2] <= ~(SW[0] & SW[1]);	//与非门
			rLED_Out[3] <= ~(SW[0] | SW[1]);	//或非门
			rLED_Out[4] <= (SW[0] & (~SW[1])) | (~SW[0] & SW[1]);	//异或门
			rLED_Out[5] <= ~((SW[0] & (~SW[1])) | (~SW[0] & SW[1]));	//同或门
		end
		
	assign LED_Out = rLED_Out;
		
endmodule