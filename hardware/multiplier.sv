module multiplier ( A, B, out);
	input signed [15:0] A, B;
	output signed [15:0] out;
	logic signed [15:0] result;

	assign result = A*B;
	assign out = result [15:0];
endmodule
