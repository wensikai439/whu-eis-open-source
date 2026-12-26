module Mux(a3,a2,a1,a0,s, b);
parameter k=1;
input [k-1:0]a3;
input [k-1:0]a2;
input [k-1:0]a1;
input [k-1:0]a0;
input [3:0]s;
output [k-1:0]b;
assign b=({k{s[0]}}&a0)|({k{s[1]}}&a1)|({k{s[2]}}&a2)|({k{s[3]}}&a3);//多位选择,k{s[0]}把s[0]写k位,每一位按位与
endmodule

module Dec(a,b);
parameter n=2;
parameter m=4;
input[n-1:0]a;
output [m-1:0]b;
assign b=1<<a;
endmodule

module Enc(a,b);
input [7:0]a;
output reg [2:0]b;
always @(*) begin
  case(a)
  8'b0000_0001:b<=3'b000;
  8'b0000_0010:b<=3'b001;
  //………………………………
  default:b<=3'bxxx;
  endcase


end
endmodule

module Enc42(a, b) ;
  input  [3:0] a ;
  output [1:0] b ;
  assign b = {a[3] | a[2], a[3] | a[1]} ;
endmodule // Enc42

module FullAdder2(a,b,cin,cout,s);
input a,b,cin;
output cout,s;
wire s=a^b^cin;//这个跟全减器一样的
wire cout=(a&b)|(a&cin)|(b&cin);//全减器有自己的结果
endmodule

module Dec(a,b);
input [2:0]a;
output reg[7:0]b;
always @(*) begin
  case(a)
  0:b<=0000_0001;
  1:b<=0000_0010;//译码
  //…………………………
  endcase
end

endmodule

module DFF(clk,next,out);
parameter n=1;
input clk;
input [n-1:0]next;
output [n-1:0]out;
always @(posedge clk) begin
  out<=next;
end
endmodule

//移位寄存器
module Shift_Register1(clk,rst,sin,out,left,right,load,in);//双向移位寄存器
parameter n=4;
input clk,rst,left,right,load,sin;//时钟,赋值,左移([n-2,0]+sin),右移(sin+[n-1,1])
input [n-1:0]in;//输入
output [n-1:0]out;
reg[n-1:0]next;
DFF#(n)cnt(clk,next,out);//把next作为输出
always@(*)begin
  casex({rst,left,right,load})//这种写法比较重要,casex
  4'b1xxx:next=0;//复位,为0
  4'b01xx:next={out[n-2],sin};//left
  4'b001x:next={sin,out[n-1:1]};//right
  4'b0001:next=in;//load加载in,把next中的东西都拿出来装in,输入并行信号in
  default:next=out;//hold
  endcase
end
endmodule

//计数器的实现方式
module Counter(clk,rst,out);
input rst,clk;
output [2:0]out;
reg [2:0]next;
DFF#(3)cnt(clk,next,out);//next->out
always@(*)begin
  casex({rst,next})
  4'b1xx:next=0;
  4'd0:next=1;
  4'd1:next=2;
  4'd2:next=3;
  4'd3:next=4
  4'd4:next=5
  4'd5:next=0
  default:next=next;
  endcase
end
endmodule

// 寄存器模块Counter
module Counter (clk, rst, count);
  parameter n =3;
  input rst, clk ;        // 模块输入端口定义:reset and clock
  output[n-1:0] count;   // 模块输出端口定义:output
  // if rst=0计数器复位,else 计数器加1
   wire [n-1:0]  next = (rst==0? 0: count+1);  
 //通过参数引用采用n个D触发器构建State register
   DFF # (n)  cnt(clk, next, out);
endmodule
