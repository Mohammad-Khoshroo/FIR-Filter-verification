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
