module VendingMachineControl(out,sw,cs,key,csled,clk,dispense,dp,led);
input [6:0]sw;
output [6:0]csled;
input clk;
input[2:0]key;
output [3:0]led;
output [1:0]cs;
output dp;
input dispense;
output out;
data data_inst
(
	.out(out) ,	// output  out_sig
	.sw(sw) ,	// input [6:0] sw_sig
	.cs(cs) ,	// output [1:0] cs_sig
	.key(key) ,	// input [2:0] key_sig
	.csled(csled) ,	// output [6:0] csled_sig
	.clk(clk) ,	// input  clk_sig
	.dispense(dispense) , 	// input  dispense_sig
	.dp(dp) ,	// output  dp_sig
	.led(led) 	// output [2:0] led_sig
);
defparam data_inst.nickel = 'b0000000101;
defparam data_inst.dime = 'b0000001010;
defparam data_inst.quarter = 'b0000011001;
endmodule