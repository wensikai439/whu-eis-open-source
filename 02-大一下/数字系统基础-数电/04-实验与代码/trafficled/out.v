module out(in,reset,newclk,clk,gns,yns,rns,gew,yew,rew);
input in,reset,clk;
output reg gns,yns,rns,gew,yew,rew,newclk;
reg [63:0]count;
reg q1=0,q0=0;
reg d1=0;
initial begin
newclk=0;
count=64'd0;
end

always@(posedge clk)
begin
if(count==64'd25_000_000-1)begin
count<=64'd0;
newclk<=~newclk;
end
else begin
count<=count+1'd1;
newclk<=newclk;
end
end
always@(posedge newclk)begin
q0<=d1;
q1<=q0;
d1<=(~q1&q0)|(~q1&in);

if(reset) 
begin
q1<=0;
q0<=0;
end
gns<=~q1&(~q0);
yns<=~q1&q0;
rns<=q1;
gew<=q1&q0;
yew<=~q0&q1;
rew<=~q1;
end
endmodule