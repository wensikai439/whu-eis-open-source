module trafficled(carew,reset,clk,gns,yns,rns,gew,yew,rew,newclk,a2,c3);
input carew,reset,clk;
output gns,yns,rns,gew,yew,rew,newclk,a2,c3;
assign a2=0,c3=0;
out out_inst
(
	.in(carew) ,	// input  in_sig
	.reset(reset) ,	// input  reset_sig
	.newclk(newclk),
	.clk(clk) ,	// input  clk_sig
	.gns(gns) ,	// output  gns_sig
	.yns(yns) ,	// output  yns_sig
	.rns(rns) ,	// output  rns_sig
	.gew(gew) ,	// output  gew_sig
	.yew(yew) ,	// output  yew_sig
	.rew(rew) ,	// output  rew_sig
);

endmodule