module Adder (A, B, out); 
			  
	input signed [15:0] A; 
	input signed  [15:0] B; 
	output signed [15:0] out;

	assign out = A + B ;
	
endmodule
