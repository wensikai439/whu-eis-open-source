
`timescale 1ns/100ps
module display(key,clk,a_g,csout);
input key;

//reg key_do
wire key_do;


input clk;
output [6:0]a_g;
output [5:0]csout;

reg [3:0] num;
reg [2:0]position;


reg [2:0] i;
reg [27:0] counter;

reg [10:0]totalnum;
reg [3:0] num1;
reg [3:0] num2;
reg [3:0] num3;
reg [3:0] num4;
reg [3:0] num5;
reg [3:0] num6;

//reg [10:0] multiplednum1;
//reg [10:0] multiplednum2;


reg [2:0] X;


//wire [3:0] num_value [2:0];
//
//assign num_value[0] = 3;
//assign num_value[1] = 4;
//assign num_value[2] = 5;

//always@(posedge clk or posedge key_do) begin
	always@(posedge clk ) begin
	if(key_do)
	    X=X+1;
   num1<='d4;
	num2<='d4;
	num3<='d6;
//	multiplednum1={num1,2'b000000}+{num1,2'b00000}+{num1,2'b00};
//	multiplednum2={num2,2'b000}+{num2,2'b0};
//	totalnum=multiplednum1+multiplednum2+num3;
//	totalnum=totalnum+X+X+X;
	totalnum=num1*100+num2*10+num3+X*3;
	num6<=totalnum%10;
	num5<=(totalnum/10)%10;
	num4<=(totalnum/100)%10;
	
	
   counter <= counter + 1;
	if( (counter&4'b1111) == 0 ) begin
		
		
	   case(i)
		'd0: 
		begin
		num<=X[2];
		position <= 'd0;
		end
		
		'd1:
		begin
		num<=X[1];
		position <= 'd1;
		end
		
		'd2:
		begin
		num<=X[0];
		position <= 'd2;
		end
		
		'd3: 
		begin
		num<=num4;
		position <= 'd3;
		end
		
		'd4:
		begin
		num<=num5;
		position <= 'd4;
		end
		
		'd5:
		begin
		num<=num6;
		position <= 'd5;
		end
		//'d3: 
		//begin
		//num<='d4;
		//position <= 'd0;
		//end
		
		//'d4:
		//begin
		//num<='d4;
		//position <= 'd1;
		//end
		
		//'d5:
		//begin
		//num<='d6;
		//position <= 'd2;
		//end
		
		
		

		default:
		begin
		num<='d0;
		position<='d0;
		end
		
		endcase;
		
		
		i<=(i+1)%6;
	end
	
	
	
end



seg_dec seg_dec_inst
(
	.num(num) ,	// input [3:0] num_sig
	.a_g(a_g) 	// output [6:0] a_g_sig
);


cschoose cschoose_inst
(
	.position(position) ,	// input [2:0] position_sig
	.csout(csout) 	// output [5:0] csout_sig
);

key_filter key_filter_inst
(
	.clk(clk) ,	// input  clk_sig
	.rst_n(1) ,	// input  rst_n_sig
	.key_in(key) ,	// input  key_in_sig
	.key_flag(key_do) 	// output  key_flag_sig
);

//multiply multiply_inst
//(
//	.clk(clk) ,	// input  clk_sig
//	.mult_begin(mult_begin) ,	// input  mult_begin_sig
//	.mult_op1(mult_op1_sig) ,	// input [31:0] mult_op1_sig
//	.mult_op2(mult_op2_sig) ,	// input [31:0] mult_op2_sig
//	.product(product_sig) ,	// output [63:0] product_sig
//	.mult_end(mult_end_sig) 	// output  mult_end_sig
//);



//
//reg clk;
//
//initial clk <= 1'b0;
//initial i <= 0;
//always #10 clk <= ~clk;
//
//always@ (posedge clk) begin
//	i <= (i+1) % 3;
//	#5
//	num <= i;
//	position <= i;
//end


//always begin
//	i <= (i+1) % 3;
//	#5;
//	num <= i;
//	#5;
//	position <= i;
//	#5;
//	end

//initial begin
//	i = 0;
//	position = 0;
//	num = 4;
//
//	repeat(230) begin
//		i = (i+1) % 3;
//		#5;
//		num = i;
//		#5;
//		position = i;
//		#5;
//	
//	end
//end
endmodule