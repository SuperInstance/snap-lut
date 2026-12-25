// Puts every angle of the circle through the module, one a clock, and prints
// what comes out. test/check.py knows what should.
`timescale 1ns / 1ps
module every_angle_tb;
    reg clk = 0, rst_n = 0, valid = 0;
    reg [15:0] angle = 0;
    wire [15:0] snapped, c, margin;
    wire safe, ready;
    constraint_snap_top dut(clk, rst_n, angle, valid, snapped, c, safe, margin, ready);
    always #5 clk = ~clk;
    always @(negedge clk) if (ready) $display("%0d %0d %0d %0d", snapped, c, safe, margin);
    integer i;
    initial begin
        @(negedge clk) rst_n = 1;
        for (i = 0; i < 25737; i = i + 1) @(negedge clk) begin angle = i; valid = 1; end
        @(negedge clk) valid = 0;
        repeat (6) @(negedge clk);
        $finish;
    end
endmodule
