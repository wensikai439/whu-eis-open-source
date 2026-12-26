module doublekill2(
input [3:0]op1,
input [3:0]op2,
input clk,
input  con,
output reg [4:0]ans,
output reg [7:0]fu,
output reg ct,
output [5:0]choose,
output [6:0]show
);

reg [30:0]flag;
reg op;
initial begin flag=0; op=0; fu=8'b11111111;end
always@(posedge clk) begin flag=flag+1;     if(flag>=30'd1073741820) flag<=0; end
always @(posedge op) begin
    case(ct)
        1'b0: ct<=1'b1;
        default: ct<=1'b0;
    endcase
end

always @(posedge clk) begin


     
    //if(flag>=30'd536870912)
    // begin
    // ans<=op1+op2;
    // end
    // else
     //begin
        //if(op1<op2)
        //begin
        //    ans<=op2-op1;
        //    fu=8'b11111111;
        //end
        //else
        //begin
        //    ans<=op1-op2;
        //    fu=8'b00000000;
        //end
     //end
     
    
end


reg [3:0]ans1;
reg [3:0]ans2;
reg [3:0]ans3;
reg [3:0]ans4;
reg [3:0]ans5;
reg [3:0]ans6;
always @(posedge clk) begin
    
    ans3<=op1/10;
    ans2<=op1%10;
    ans1<=op2/10;
    ans6<=op2%10;
    //ans5<=ans/10;
    //ans4<=ans%10;
end


shownum shownum_inst
(
    .CLK(clk) ,    // input  CLK_sig
    .ans1(ans1) ,    // input [3:0] ans1_sig
    .ans2(ans2) ,    // input [3:0] ans2_sig
    .ans3(ans3) ,    // input [3:0] ans3_sig
    .ans4(ans4) ,    // input [3:0] ans4_sig
    .ans5(ans5) ,    // input [3:0] ans5_sig
    .ans6(ans6) ,    // input [3:0] ans6_sig
    .choose(choose) ,    // output [5:0] choose_sig
    .show(show)     // output [6:0] show_sig
);

endmodule
