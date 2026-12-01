`timescale 1 ns / 1ns
module tb();

	logic  clk = 0, rst = 0, start = 0;
	logic [15:0] xBus;
	wire  done;
	wire  readMem, writeMem;
	wire  [15:0] Result;
	wire  [3:0] yAddress, xAddress;
		
	FIRFilter IP(.clk(clk), .rst(rst), .start(start), .done(done), .readMem(readMem), .writeMem(writeMem),
              	.xAddress(xAddress), .yAddress(yAddress), .xBus(xBus), .Result(Result));
				
	Memory #(16) xmem (.clk(clk), .rst(rst), .readMem(readMem), .writeMem(1'b0), .addrBus(xAddress), .inBus(), .outBus(xBus));
	Memory #(16) ymem (.clk(clk), .rst(rst), .readMem(1'b0), .writeMem(writeMem), .addrBus(yAddress), .inBus(Result), .outBus());

    always #5 clk = ~clk;
	// Reseting
	initial begin
		#7 rst = 1'b1;
		#26 rst = 1'b0;
		@(negedge clk); 
		
	end

	// Applying inputs
	initial begin
		#25 start = 1'b1;
		#24 start = 1'b0;	
	end

endmodule 
