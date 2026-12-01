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
