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
