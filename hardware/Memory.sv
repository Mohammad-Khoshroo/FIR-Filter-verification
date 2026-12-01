module Memory #(parameter N = 16) (clk, rst, readMem, writeMem, addrBus, inBus, outBus);

	input clk, rst, readMem, writeMem;
	input [N-1:0] inBus; 
	input [3:0]addrBus; 
	output [N-1:0] outBus;

	logic [N-1:0] memData[0:16];
	logic [N-1:0] outReg;

	integer i;
	initial begin
		for(i = 0; i < 16; i = i+1)
			memData[i] = {N {1'b1}}; 
			$readmemb( "Datamem.txt" ,memData,0 ,15);   
	end

	always @(posedge clk, posedge rst)
		begin
			if(rst == 1'b1)
			begin
				for(i = 0; i < 16; i = i+1)
				memData[i] = {N {1'b1}}; 
				$readmemb( "Datamem.txt" ,memData,0 ,15 );
			end
			else if(clk == 1'b1)
			begin
				if(writeMem == 1'b1)
				begin
				memData[addrBus] = inBus;
				$writememb("output.txt",memData,0 ,15);
				end
			end
    end

	always @(posedge readMem, addrBus) // Async read
	begin
		if(readMem == 1'b1) 
		begin
			outReg = memData[addrBus];
		end
	end
  
	assign outBus = ( writeMem == 1'b0) ? outReg :16'bz;

endmodule
