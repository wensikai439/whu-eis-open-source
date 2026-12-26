module shownum
(
    input CLK,
    input [3:0]ans1,
  input [3:0]ans2,
  input [3:0]ans3,
  input [3:0]ans4,
  input [3:0]ans5,
  input [3:0]ans6,
  output reg [5:0]choose,
  output reg [6:0]show
);
  reg operate;
  reg [9:0]Count;
  reg [3:0]num;
  initial begin choose = 6'b011111;Count=0;operate=0;end
  always@(posedge CLK)
    begin
        case(num)
        4'b0000:show=7'b0111111;//0
        4'b0001:show=7'b0000110;//1
        4'b0010:show=7'b1011011;//2
        4'b0011:show=7'b1001111;//3
        4'b0100:show=7'b1100110;//4
        4'b0101:show=7'b1101101;//5
        4'b0110:show=7'b1111101;//6
        4'b0111:show=7'b0000111;//7
        4'b1000:show=7'b1111111;//8
        default:show=7'b1101111;//9
        
        endcase
    end
    
    always@(posedge operate)
        begin
            case(choose)
            6'b011111:begin num<=ans4;choose<=6'b111110;end
            6'b111110:begin num<=ans5;choose<=6'b111101;end
            6'b111101:begin num<=ans6;choose<=6'b111011;end
            6'b111011:begin num<=ans1;choose<=6'b110111;end
            6'b110111:begin num<=ans2;choose<=6'b101111;end
            6'b101111:begin num<=ans3;choose<=6'b011111;end
            default :begin num<=ans4;choose<=6'b111110;end
            endcase
        end
    always@(posedge CLK)Count=Count+1;
    always@(posedge Count[9])operate=~operate;
endmodule