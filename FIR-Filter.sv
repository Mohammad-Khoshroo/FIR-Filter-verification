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


`timescale 1 ns / 1ns
module FIR_TB();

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


module Controller_FIR (clk, rst, start, done, initR, ldx, ldC, ldR, ldD,incpntrC, initpntrC, inityAddr, 
					   initxAddr, pntrcCo, yAddrCo, incxAddr, incyAddr, readMem, writeMem);
					
	input  clk, rst, start;
	input  yAddrCo, pntrcCo;
	output logic readMem, writeMem;
	output logic done, initR, ldx, ldC, ldR, ldD, incpntrC, initpntrC, inityAddr, initxAddr, incxAddr, incyAddr ;

	parameter [2:0] Idle = 0, Start = 1, Init = 2, Loadx = 3, Cal = 4, Writey = 5;
	logic [2:0] pstate,nstate;

	always @(posedge clk, posedge rst)begin
		if (rst) 
			pstate <= Idle;
		else 
			pstate <= nstate;
	end
			
	always @(pstate, start, pntrcCo, yAddrCo) begin
	
		done = 1'b0;
		ldx = 1'b0; ldC = 1'b0; ldR = 1'b0; ldD = 1'b0; initpntrC = 1'b0; 
		inityAddr = 1'b0; initxAddr = 1'b0; incxAddr = 1'b0; incyAddr = 1'b0;
		readMem = 1'b0; writeMem = 1'b0; initR = 1'b0;
		
		case (pstate)
			Idle : begin
				nstate = start ? Start :Idle;
				done=1;
			end	

			Start : begin 
				nstate = start ? Start :Init;
			end
	
			Init : begin
				nstate = Loadx;
				initxAddr = 1;
				inityAddr = 1;
				initpntrC = 1;
			end

			Loadx : begin
				nstate = Cal;
				readMem=1;
				ldx = 1;
				initR = 1;
			end
			
			Cal : begin
				nstate = pntrcCo ? Writey : Cal;
				incpntrC = 1;
				ldR = 1;
			end
			
			Writey : begin
				nstate = yAddrCo ? Idle : Loadx;
				writeMem = 1;
				incyAddr = 1;
				incxAddr = 1;
			end
			
			default: nstate = Idle;
		endcase
	end  
		
endmodule







module LUT (address, data);
	input [3:0]address;
	output logic [15:0] data;
	
	always @(address) begin
		case(address)
		0: data =  16'b0000000000000000;   //0
		1: data =  16'b0000000000000000;   //0
		2: data =  16'b0000000000000001;   //1
		3: data =  16'b0000000000000001;   //1
		4: data =  16'b0000000000000010;   //2 
		5: data =  16'b0000000000000010;   //2
		6: data =  16'b0000000000000011;   //3
		7: data =  16'b0000000000000010;   //2
		8: data =  16'b0000000000000001;   //1
		9: data =  16'b1111111111111111;   //-1
		10: data = 16'b1111111111111110;   //-2
		11: data = 16'b1111111111111101;   //-3
		12: data = 16'b1111111111111101;   //-3
		13: data = 16'b1111111111111111;   //-1
		14: data = 16'b0000000000000001;   //1
		15: data = 16'b0000000000000100;   //4
		endcase
	end
	
endmodule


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





module Register #(parameter N = 16)(clk, rst, init, load, inReg, outReg);
  
  input  clk, rst, load, init;
  input signed [N-1:0] inReg;
  output logic signed [N-1:0] outReg;
  
  always @(posedge clk, posedge rst) begin
        if (rst)
            outReg <= {(N){1'b0}};
        else if (init) outReg <= {(N){1'b0}};
        else if (load)
            outReg <= inReg;
  end  
                           
endmodule



module Adder (A, B, out); 
			  
	input signed [15:0] A; 
	input signed  [15:0] B; 
	output signed [15:0] out;

	assign out = A + B ;
	
endmodule

module Counter #(parameter N = 16)(clk, rst, initCounter, incCounter, PI, PO, Co);
	
	input clk, rst;
	input initCounter, incCounter;
	input [N-1:0] PI;
	output logic [N-1:0] PO;
	output Co;

	always@ (posedge clk, posedge rst) begin
		if (rst) 
			PO <= {N{1'b0}};
			
		else begin
			if (initCounter) PO <= PI; 
			else if (incCounter) PO <= PO+1;
		end
	end
	
	assign Co = &PO;
	
endmodule
	
	
module multiplier ( A, B, out);
	input signed [15:0] A, B;
	output signed [15:0] out;
	logic signed [15:0] result;

	assign result = A*B;
	assign out = result [15:0];
endmodule

module RegFile (clk, rst, write_en, write_data, write_addr, read_addr, read_data);
	
	input clk, rst;
	input write_en;
	input signed [15:0] write_data;
	input [3:0] write_addr, read_addr;
	output signed [15:0] read_data;
	
	logic signed [15:0] Regfile [0:15];
	
	assign read_data = Regfile [read_addr];
	
	integer i;
	always@ (posedge clk, posedge rst) begin
		if (rst) begin
			for (i=0 ; i<=15; i=i+1) 
					Regfile[i] <= 16'b0;
		end
					
		else begin
			if (write_en) Regfile[write_addr] <= write_data;
		end
	end
	
endmodule

module ShRegFile (clk, rst, write_en, write_data, read_addr, read_data);
	
	input clk, rst;
	input write_en;
	input signed [15:0] write_data;
	input [3:0] read_addr;
	output signed[15:0] read_data;
	
	logic signed [15:0] RegFile [0:15];
	
	assign read_data = RegFile [read_addr];
	
	integer i;
	always@ (posedge clk, posedge rst) begin
		if (rst) begin
			for (i=0 ; i<=15; i=i+1) 
					RegFile[i] <= 16'b0;
		end
					
		else begin
			if (write_en) begin
				
				for (i=0 ; i<=14; i=i+1) 
					RegFile[i+1] <= RegFile [i];
				RegFile[0] <= write_data;
			end
		end
	end
	
endmodule
	

