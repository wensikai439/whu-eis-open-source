module data(out,sw,cs,key,csled,clk,dispense,dp,led);
input [6:0]sw;
output [6:0]csled;
input clk;
input[2:0]key;
output [1:0]cs;
input dispense;
output [3:0]led;
output out;
output dp=0;
reg newclk=0;
reg newclk1=0;
reg [9:0]money;
reg [63:0]counter2;
reg [63:0]counter3;
reg [9:0]needmoney=0;
reg dp=0;
reg out=0;
reg timecheck=0;
reg [1:0]cs=2'b01;
reg [6:0]csled;
reg [3:0]led=0000;
reg [9:0]change=0;
parameter nickel = 10'd5,dime=10'd10,quarter=10'd25;
reg over=0;

always@(*)
begin
case(sw)
7'b0000001:money<=10'd10;
7'b0000010:money<=10'd20;
7'b0000100:money<=10'd30;
7'b0001000:money<=10'd40;
7'b0010000:money<=10'd50;
7'b0100000:money<=10'd60;
7'b1000000:money<=10'd70;
default:money<=10'd00;
endcase
end
initial needmoney=0;



always@(posedge clk) 
begin           //csled set
if(counter2==64'd3_000)begin
counter2<=0;
newclk<=~newclk;
end
else
counter2<=counter2+1'b1;
end

always@(posedge clk) 
begin           //csled set
if(counter3==64'd10_000_000)begin
counter3<=0;
newclk1<=~newclk1;
end
else
counter3<=counter3+1'b1;
end

always@(posedge newclk1)    //
begin
    case(key)
    3'b011:begin needmoney<=needmoney+10'd25;
	              led[2]<=1;
					  end
    3'b101:begin needmoney<=needmoney+10'd10;
	 led[1]<=1;
	 end
    3'b110:begin needmoney<=needmoney+10'd5;
	 led[0]<=1;end
    default:begin needmoney<=needmoney;
	 led[2:0]<=000;end
    endcase
end

always@(posedge newclk)
begin
    cs<=~cs;
if(cs[1]&(~cs[0]))
begin
dp<=1;
if(money>=10'd80&&money<10'd90)
csled<=7'b1111111;
if(money>=10'd70&&money<10'd80)
csled<=7'b1110000;
if(money>=10'd60&&money<10'd70)
csled<=7'b1011111;
if(money>=10'd50&&money<10'd60)
csled<=7'b1011011;
if(money>=10'd40&&money<10'd50)
csled<=7'b0110011;
if(money>=10'd30&&money<10'd40)
csled<=7'b1111001;
if(money>=10'd20&&money<10'd30)
csled<=7'b1101101;
if(money>=10'd10&&money<10'd20)
csled<=7'b0110000;
if(money>=10'd0&&money<10'd10)
csled<=7'b1111110;
end
else if(cs[0]&(~cs[1]))
begin
dp<=0;
casex(money%4'd10)
10'bxxxxxx0000:csled<=7'b1111110;
default:csled<=7'b0000000;
endcase
end
end

always@(posedge newclk1)
begin
if((~dispense)&&needmoney>=money)
  begin
  if(~over)
    out<=1;
    if(change==0&&over==0)
         begin
           change<=needmoney-money;
	         over<=1;
         end
	end
	
	if(timecheck>0&&change>0)
     begin
      change<=change-10'd5;
       led[3]<=1;
      end
    if(~timecheck)
      led[3]<=0;
   

if(~((~dispense)&&needmoney>=money))
out<=0;
end

always@(posedge newclk1)
timecheck<=~timecheck;


endmodule