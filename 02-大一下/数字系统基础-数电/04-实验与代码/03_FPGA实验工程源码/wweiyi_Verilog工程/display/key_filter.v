module key_filter(
	input	clk		,//system clock ,50MHz
	input	rst_n	,//system reset ,low valid
	input	key_in	,//key input,high valid
	
	output 	key_flag //filter out,high valid  cant reg
);
	parameter CNT_20MS = 20'd100_0000;//20ms counter value

//20ms counter
	reg [19:0] cnt_delay;
	
	always@(posedge clk or negedge rst_n)begin
		if(!rst_n)
			cnt_delay <= 20'd0;
		else if(!key_in)begin
			if(cnt_delay >= CNT_20MS)
				cnt_delay <= cnt_delay;//just valid once
			else
				cnt_delay <= cnt_delay + 20'd1;
		end
		else
			cnt_delay <= 20'd0;
	end
	
	assign key_flag = (cnt_delay == CNT_20MS - 20'd1);
	
endmodule 