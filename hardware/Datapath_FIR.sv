module Datapath_FIR (clk, rst, xBus, Result, xAddress, yAddress, initR, ldx, ldC, ldR, ldD, incpntrC,
				     initpntrC, inityAddr, initxAddr, pntrcCo, yAddrCo, incxAddr, incyAddr);
	input  clk, rst;
	input  [15:0] xBus;
	output [15:0] Result;
	output [3:0]  xAddress;
	output [3:0]  yAddress;
	input  initR, ldC, ldx, ldR, ldD, initxAddr, incxAddr, incpntrC, initpntrC, inityAddr, incyAddr;
	output pntrcCo, yAddrCo;

	wire signed [15:0] addBus;
	wire signed [15:0] coefOut, xOut;
	wire signed [15:0] multBus;
	wire [3:0] PntrC;

	LUT coef (.address(PntrC), .data(coefOut));

	ShRegFile xinput (.clk(clk), .rst(rst), .write_en(ldx), .write_data(xBus), .read_addr(PntrC), .read_data(xOut));
	
	multiplier mult (.A(coefOut), .B(xOut), .out(multBus)); 
	
	Adder add (.A(multBus), .B(Result), .out(addBus)); 
	
	Counter #(4) pntrc (.clk(clk), .rst(rst), .initCounter(initpntrC), .incCounter(incpntrC), .PI(4'b0), .PO(PntrC), .Co(pntrcCo));
	
	Counter #(4) xaddr (.clk(clk), .rst(rst), .initCounter(initxAddr), .incCounter(incxAddr), .PI(4'b0), .PO(xAddress), .Co());
	
	Counter #(4) yaddr (.clk(clk), .rst(rst), .initCounter(inityAddr), .incCounter(incyAddr), .PI(4'b0), .PO(yAddress), .Co(yAddrCo));
	
	Register #(16) resReg (.clk(clk), .rst(rst), .init(initR), .load(ldR), .inReg(addBus), .outReg(Result));
	
endmodule
