module carControl
(
	CLK,switch, light
);

	input [2:0] switch;
	input CLK;
	output [ 7:0]light;
	reg [7:0]light;
	reg CLK1=0;
	reg [25:0]count;
	reg [3:0]state;
	parameter T05s =26'd25_000000;
	
	always @ (posedge CLK)
		begin
			state[3]=~switch[0]&~switch[1]&~switch [2];	//simple
			state[2]=~switch[0]&~switch[1]&switch[2]; //left
			state[1]=~switch [0] &switch[ 1]&~switch[2];//stop
			state[0]=switch[0]&~switch[1]&~switch[2];//right
			
			if ((count ==T05s - 26'b1))
				begin
					count <= 0;
					CLK1 <=~CLK1;
				end
			else
				count <= count + 1;
		end
	always @ (posedge CLK1)
	begin
		if(state[1])
			begin
				if(light[7:0]== 8'b0000_0000)
					light[7:0]<= 8'b1110_0111;
				if(light[7:0]== 8'b1110_0111)
					light[7:0]<= 8'b0000_0000;
			end
		if(state[3])
			light<=8'b0000_0000;
		if(state[0])
			begin
				if (light[7: 0]==8'b00000000|light [7: 0]==8'b11100111)
					light[7:0]<=8'b00000100;
				else
					light [7:0]<={ 5'b0, light[0] ,light[2] ,light [1] };
			end
		if (state[2])
			begin
				if (light [7:0]==8'b00000000 | light[7:0]==8'b11100111)
					light[7:0]<=8'b00100000;
				else
					light[7:0]<={ light[6],light[5],light[7],5'b0 };
				end
	end
	
endmodule
