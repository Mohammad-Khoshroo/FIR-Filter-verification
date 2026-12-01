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
