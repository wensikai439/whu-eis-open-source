module eight2two
(
		in, out, C, CLK
);

		input [3:0] in;
		input C, CLK;
		output [3:0] out;
		
		reg [3:0] out_tmp;
		integer flag;
		
		always @ (posedge CLK)
			begin
				if (C==0)
					begin
						flag = in[3]*'d2+in[2]*'d4+in[1]*'d2+in[0];
						if (flag > 4)
							out_tmp <= in + 4'b1010;
						else 
							out_tmp <= in;
					end
				else
					begin 
						flag = in[3]*'d8+in[2]*'d4+in[1]*'d2+in[0];
					if (flag > 4)
						out_tmp <= in - 4'b1010;
					else 
						out_tmp <= in;
					end
			end
		
		assign out = out_tmp;
		
endmodule 