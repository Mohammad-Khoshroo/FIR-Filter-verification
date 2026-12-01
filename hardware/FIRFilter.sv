module FIRFilter (clk, rst, start, done, readMem, writeMem, xAddress, yAddress, xBus, Result);
	input clk, rst;
	input start;
	input  signed [15:0] xBus;
	output signed [15:0] Result;
	output [3:0] xAddress;
	output [3:0] yAddress;
	output readMem, writeMem, done;
	
	wire initR, ldx, ldC, ldR, ldD;
	wire initpntrC, inityAddr, initxAddr, pntrcCo, yAddrCo, incxAddr, incyAddr;
	
	Controller_FIR cu(.clk(clk), .rst(rst), .start(start), .done(done), .initR(initR), .ldx(ldx),
					  .ldC(ldC), .ldR(ldR), .ldD (ldD),.incpntrC(incpntrC),.initpntrC(initpntrC),
					  .inityAddr(inityAddr), .initxAddr(initxAddr), .pntrcCo(pntrcCo), .yAddrCo(yAddrCo),
					  .incxAddr(incxAddr), .incyAddr(incyAddr), .readMem(readMem), .writeMem(writeMem));

	Datapath_FIR   dp(.clk(clk), .rst(rst), .xBus(xBus), .Result(Result), .xAddress(xAddress), .yAddress(yAddress),
					  .initR(initR), .ldx(ldx), .ldC(ldC), .ldR(ldR), .ldD (ldD),.incpntrC(incpntrC), .initpntrC(initpntrC),
					  .inityAddr(inityAddr), .initxAddr(initxAddr), .pntrcCo(pntrcCo),.yAddrCo(yAddrCo), .incxAddr(incxAddr),
					  .incyAddr(incyAddr));
	
endmodule
