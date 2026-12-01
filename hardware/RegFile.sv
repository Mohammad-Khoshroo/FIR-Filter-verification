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
